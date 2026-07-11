from pathlib import Path

from app.models.schemas import (
    ChefResponse,
    IngredientDetection,
    IngredientItem,
    RecipeIngredient,
    RecipeOption,
    RecipeStep,
    SourceReference,
)
from app.storage.chat_history import ChatHistoryStore


def sample_response() -> ChefResponse:
    return ChefResponse(
        summary="推荐西红柿炒鸡蛋。",
        identified_ingredients=["西红柿", "鸡蛋"],
        recipes=[
            RecipeOption(
                title="西红柿炒鸡蛋",
                summary="十五分钟家常菜",
                difficulty="简单",
                cooking_time_minutes=15,
                servings=2,
                ingredients=[
                    RecipeIngredient(name="西红柿", amount="2 个"),
                    RecipeIngredient(name="鸡蛋", amount="3 个"),
                ],
                steps=[
                    RecipeStep(order=1, instruction="西红柿切块，鸡蛋打散。"),
                    RecipeStep(order=2, instruction="依次炒熟并调味。"),
                ],
                source_ids=["local:西红柿炒鸡蛋.md"],
            )
        ],
        sources=[
            SourceReference(
                id="local:西红柿炒鸡蛋.md",
                source_type="local",
                title="西红柿炒鸡蛋",
                reference="西红柿炒鸡蛋.md",
                relevance=0.82,
            )
        ],
    )


def test_structured_response_round_trip() -> None:
    response = sample_response()
    restored = ChefResponse.model_validate_json(response.model_dump_json())

    assert restored.recipes[0].title == "西红柿炒鸡蛋"
    assert restored.sources[0].source_type == "local"


def test_ingredient_detection_requires_confirmation() -> None:
    detection = IngredientDetection(
        ingredients=[
            IngredientItem(name="西红柿", confidence="high"),
            IngredientItem(name="鸡蛋", amount_hint="3 个", confidence="medium"),
        ]
    )

    assert detection.needs_confirmation is True
    assert [item.name for item in detection.ingredients] == ["西红柿", "鸡蛋"]


def test_chat_history_persists_structured_result(tmp_path: Path) -> None:
    store = ChatHistoryStore(tmp_path / "chat_history.db")
    response = sample_response()

    store.append_message("thread-1", "user", "西红柿和鸡蛋")
    store.append_message(
        "thread-1",
        "assistant",
        response.summary,
        result=response.model_dump(mode="json"),
    )

    messages = store.get_messages("thread-1")
    threads = store.list_threads()

    assert len(messages) == 2
    assert messages[1]["result"]["recipes"][0]["title"] == "西红柿炒鸡蛋"
    assert threads[0]["thread_id"] == "thread-1"

    store.clear_thread("thread-1")
    assert store.get_messages("thread-1") == []
