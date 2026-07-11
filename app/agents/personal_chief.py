from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any, Iterable

from langchain.agents import create_agent
from langchain.agents.structured_output import ToolStrategy
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.checkpoint.sqlite import SqliteSaver

from app.agents.model_factory import create_chat_model
from app.common.logger import logger
from app.models.schemas import ChefResponse, SourceReference
from app.storage import get_chat_history_store
from app.tools import search_recipe_knowledge, web_search


PROJECT_ROOT = Path(__file__).resolve().parents[2]
CHECKPOINT_PATH = PROJECT_ROOT / "db" / "personal_chief.db"
CHECKPOINT_PATH.parent.mkdir(parents=True, exist_ok=True)

checkpointer = SqliteSaver(
    sqlite3.connect(CHECKPOINT_PATH, check_same_thread=False)
)
checkpointer.setup()

model = create_chat_model()

system_prompt = """
你是一名谨慎、实用的私人厨师 Agent。

处理顺序：
1. 如果请求中包含“用户已确认食材”，它们是本次检索的权威食材清单，不得擅自替换。
2. 如果只有图片，先识别可见食材；不确定的内容必须说明，不得仅凭图片断言食材新鲜或安全。
3. 必须先调用 search_recipe_knowledge，以“食材 + 时间、口味、难度、忌口”等限制组成检索词。
4. 只有本地工具返回 found=false 或 error 时，才调用 web_search。
5. 只能引用工具返回的 source_id，不得编造本地文件名、网页 URL 或相关度。
6. 最终必须通过 ChefResponse 结构化工具返回结果，最多给出 3 道菜。
7. 每道菜必须包含可执行的用量和有顺序的步骤；资料不足时明确说明，不要补造关键事实。
8. 涉及过敏、变质、未熟食材时给出简短安全提醒，但不要做医疗诊断。
"""

agent = create_agent(
    model=model,
    tools=[search_recipe_knowledge, web_search],
    checkpointer=checkpointer,
    system_prompt=system_prompt,
    response_format=ToolStrategy(
        ChefResponse,
        tool_message_content="结构化菜谱方案已生成。",
    ),
)


def _event(event_type: str, **payload: Any) -> str:
    return json.dumps(
        {"type": event_type, **payload},
        ensure_ascii=False,
        separators=(",", ":"),
    ) + "\n"


def _content_to_text(content: Any) -> tuple[str, str | None]:
    if isinstance(content, str):
        return content, None

    text_parts: list[str] = []
    image_url: str | None = None
    if isinstance(content, list):
        for part in content:
            if not isinstance(part, dict):
                continue
            if part.get("type") == "text":
                text_parts.append(str(part.get("text", "")))
            elif part.get("type") == "image":
                image_url = str(part.get("url", "")) or image_url
            elif part.get("type") == "image_url":
                image_data = part.get("image_url")
                if isinstance(image_data, dict):
                    image_url = str(image_data.get("url", "")) or image_url
    return "".join(text_parts), image_url


def _parse_tool_sources(message: ToolMessage) -> list[SourceReference]:
    if not isinstance(message.content, str):
        return []
    try:
        payload = json.loads(message.content)
    except (TypeError, json.JSONDecodeError):
        return []

    sources = []
    for item in payload.get("sources", []):
        try:
            sources.append(SourceReference.model_validate(item))
        except Exception:
            logger.warning("Ignoring invalid source payload: %s", item)
    return sources


def _merge_verified_sources(
    response: ChefResponse,
    collected_sources: Iterable[SourceReference],
) -> ChefResponse:
    source_by_id: dict[str, SourceReference] = {}
    for source in collected_sources:
        source_by_id[source.id] = source

    sources = list(source_by_id.values())
    valid_ids = set(source_by_id)
    recipes = [
        recipe.model_copy(
            update={
                "source_ids": [
                    source_id
                    for source_id in recipe.source_ids
                    if source_id in valid_ids
                ]
            }
        )
        for recipe in response.recipes
    ]
    return response.model_copy(update={"sources": sources, "recipes": recipes})


def stream_recipe_events(
    prompt: str,
    image: str | None,
    thread_id: str,
    confirmed_ingredients: list[str] | None = None,
):
    """Run the chef agent and emit newline-delimited JSON UI events."""
    confirmed = [
        ingredient.strip()
        for ingredient in (confirmed_ingredients or [])
        if ingredient.strip()
    ]
    display_content = prompt.strip()
    if confirmed:
        display_content = (
            f"{display_content}\n已确认食材：{', '.join(confirmed)}"
        ).strip()

    history_store = get_chat_history_store()
    history_store.append_message(
        thread_id,
        "user",
        display_content,
        image_url=image,
    )

    agent_prompt = prompt.strip()
    if confirmed:
        agent_prompt = (
            f"用户已确认食材：{', '.join(confirmed)}\n"
            f"用户需求：{agent_prompt or '请推荐合适的菜谱。'}"
        )

    if image and image.strip():
        message = HumanMessage(
            content=[
                {"type": "image_url", "image_url": {"url": image}},
                {"type": "text", "text": agent_prompt},
            ]
        )
    else:
        message = HumanMessage(content=agent_prompt)

    logger.info(
        "Starting chef agent: thread_id=%s, confirmed_ingredients=%s, has_image=%s",
        thread_id,
        confirmed,
        bool(image),
    )

    emitted_statuses: set[str] = set()
    collected_sources: dict[str, SourceReference] = {}
    final_response: ChefResponse | None = None

    def status(stage: str, label: str):
        if stage in emitted_statuses:
            return None
        emitted_statuses.add(stage)
        return _event("status", stage=stage, label=label)

    initial_status = status("analyzing", "正在分析你的需求")
    if initial_status:
        yield initial_status

    config = {"configurable": {"thread_id": thread_id}}

    try:
        for part in agent.stream(
            {"messages": [message]},
            config,
            stream_mode=["updates"],
            version="v2",
        ):
            if part.get("type") != "updates":
                continue

            updates = part.get("data", {})
            if not isinstance(updates, dict):
                continue

            for update in updates.values():
                if not isinstance(update, dict):
                    continue

                structured = update.get("structured_response")
                if structured is not None:
                    final_response = (
                        structured
                        if isinstance(structured, ChefResponse)
                        else ChefResponse.model_validate(structured)
                    )

                for completed_message in update.get("messages", []):
                    if isinstance(completed_message, AIMessage):
                        for tool_call in completed_message.tool_calls:
                            tool_name = tool_call.get("name")
                            if tool_name == "search_recipe_knowledge":
                                next_status = status(
                                    "retrieving_local",
                                    "正在检索本地菜谱库",
                                )
                            elif tool_name == "web_search":
                                next_status = status(
                                    "searching_web",
                                    "本地资料不足，正在联网补充",
                                )
                            elif tool_name == "ChefResponse":
                                next_status = status(
                                    "composing",
                                    "正在整理菜谱方案",
                                )
                            else:
                                next_status = None

                            if next_status:
                                yield next_status

                    if isinstance(completed_message, ToolMessage):
                        new_sources = _parse_tool_sources(completed_message)
                        changed = False
                        for source in new_sources:
                            if source.id not in collected_sources:
                                collected_sources[source.id] = source
                                changed = True
                        if changed:
                            yield _event(
                                "sources",
                                items=[
                                    source.model_dump(mode="json")
                                    for source in collected_sources.values()
                                ],
                            )

        if final_response is None:
            raise RuntimeError("Agent finished without a structured ChefResponse")

        final_response = _merge_verified_sources(
            final_response,
            collected_sources.values(),
        )
        result_payload = final_response.model_dump(mode="json")
        history_store.append_message(
            thread_id,
            "assistant",
            final_response.summary,
            result=result_payload,
        )

        yield _event("result", data=result_payload)
        yield _event("done")
    except GeneratorExit:
        logger.info("Client closed chef stream: thread_id=%s", thread_id)
        raise
    except Exception as exc:
        logger.exception("Chef agent failed: thread_id=%s", thread_id)
        yield _event(
            "error",
            message="菜谱生成失败，请检查模型配置、网络或稍后重试。",
        )
        yield _event("done")


# Backward-compatible name for callers that imported the previous generator.
search_recipes = stream_recipe_events


def clear_messages(thread_id: str) -> None:
    logger.info("Clearing conversation: thread_id=%s", thread_id)
    checkpointer.delete_thread(thread_id)
    get_chat_history_store().clear_thread(thread_id)


def list_threads() -> list[dict[str, str]]:
    return get_chat_history_store().list_threads()


def get_messages(thread_id: str) -> list[dict[str, Any]]:
    stored_messages = get_chat_history_store().get_messages(thread_id)
    if stored_messages:
        return stored_messages

    # Compatibility for conversations created before structured UI history existed.
    checkpoint = checkpointer.get({"configurable": {"thread_id": thread_id}})
    if not checkpoint:
        return []
    messages = checkpoint.get("channel_values", {}).get("messages", [])

    result = []
    for index, message in enumerate(messages):
        if isinstance(message, HumanMessage):
            content, image_url = _content_to_text(message.content)
            role = "user"
        elif isinstance(message, AIMessage) and message.content:
            content, image_url = _content_to_text(message.content)
            role = "assistant"
        else:
            continue
        result.append(
            {
                "id": f"legacy-{index}",
                "role": role,
                "content": content,
                "image_url": image_url,
                "result": None,
                "created_at": "",
            }
        )
    return result
