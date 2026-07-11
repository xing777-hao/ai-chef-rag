import json

from langchain_core.tools import tool

from app.common.logger import logger
from app.rag import get_recipe_knowledge_base


@tool("search_recipe_knowledge")
def search_recipe_knowledge(query: str) -> str:
    """Search the curated local recipe knowledge base.

    Use this tool first when the user asks what dishes can be made from available
    ingredients. The query should include ingredient names and important
    constraints such as cooking time, difficulty, allergies, or preferred taste.
    """
    logger.info("Searching local recipe knowledge: query=%s", query)
    try:
        knowledge_base = get_recipe_knowledge_base()
        results = knowledge_base.search(query)
        items = []
        sources = []
        for document, score in results:
            source = str(document.metadata.get("source", "unknown"))
            recipe_id = str(document.metadata.get("recipe_id") or source)
            source_id = f"local:{recipe_id}"
            title = str(document.metadata.get("title", "未命名菜谱"))
            items.append(
                {
                    "recipe_id": recipe_id,
                    "title": title,
                    "content": document.page_content,
                    "source_id": source_id,
                    "relevance": round(score, 4),
                }
            )
            sources.append(
                {
                    "id": source_id,
                    "source_type": "local",
                    "title": title,
                    "reference": source,
                    "relevance": round(score, 4),
                }
            )

        return json.dumps(
            {
                "tool": "search_recipe_knowledge",
                "query": query,
                "found": bool(items),
                "results": items,
                "sources": sources,
            },
            ensure_ascii=False,
        )
    except Exception:
        logger.exception("Local recipe knowledge search failed")
        return json.dumps(
            {
                "tool": "search_recipe_knowledge",
                "query": query,
                "found": False,
                "error": "本地菜谱知识库暂时不可用，请改用 web_search。",
                "results": [],
                "sources": [],
            },
            ensure_ascii=False,
        )
