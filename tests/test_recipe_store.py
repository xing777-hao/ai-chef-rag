from __future__ import annotations

import math
from pathlib import Path

from langchain_core.embeddings import Embeddings

from app.rag.recipe_store import PROJECT_ROOT, RecipeKnowledgeBase


class KeywordEmbeddings(Embeddings):
    """Small deterministic embedding model for offline retrieval tests."""

    vocabulary = (
        "西红柿",
        "鸡蛋",
        "土豆",
        "青椒",
        "豆腐",
        "菌菇",
        "西兰花",
        "鸡肉",
        "米饭",
        "蔬菜",
        "牛油果",
        "三文鱼",
        "沙拉",
    )

    @classmethod
    def _embed(cls, text: str) -> list[float]:
        values = [float(text.count(word)) for word in cls.vocabulary]
        values.append(0.0 if any(values) else 1.0)
        magnitude = math.sqrt(sum(value * value for value in values))
        return [value / magnitude for value in values]

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._embed(text) for text in texts]

    def embed_query(self, text: str) -> list[float]:
        return self._embed(text)


def build_test_knowledge_base(tmp_path: Path) -> RecipeKnowledgeBase:
    return RecipeKnowledgeBase(
        embeddings=KeywordEmbeddings(),
        knowledge_dir=PROJECT_ROOT / "knowledge" / "recipes",
        persist_directory=tmp_path / "chroma",
        collection_name="recipe_test",
    )


def test_rebuild_is_idempotent(tmp_path: Path) -> None:
    knowledge_base = build_test_knowledge_base(tmp_path)

    first_count = knowledge_base.rebuild()
    second_count = knowledge_base.rebuild()

    assert first_count >= 6
    assert second_count == first_count
    assert knowledge_base.count() == second_count


def test_search_returns_matching_recipe_and_source(tmp_path: Path) -> None:
    knowledge_base = build_test_knowledge_base(tmp_path)
    knowledge_base.rebuild()

    results = knowledge_base.search("我有西红柿和鸡蛋，想做一道简单家常菜", k=2)
    formatted = knowledge_base.format_results(results)

    assert results
    assert results[0][0].metadata["title"] == "西红柿炒鸡蛋"
    assert "西红柿炒鸡蛋" in formatted


def test_blank_query_returns_no_results(tmp_path: Path) -> None:
    knowledge_base = build_test_knowledge_base(tmp_path)
    knowledge_base.rebuild()

    assert knowledge_base.search("   ") == []


def test_out_of_domain_query_can_trigger_web_fallback(tmp_path: Path) -> None:
    knowledge_base = build_test_knowledge_base(tmp_path)
    knowledge_base.rebuild()

    assert knowledge_base.search("牛油果三文鱼沙拉") == []


def test_distance_to_relevance_is_bounded() -> None:
    assert RecipeKnowledgeBase.distance_to_relevance(-0.2) == 1.0
    assert RecipeKnowledgeBase.distance_to_relevance(0.0) == 1.0
    assert RecipeKnowledgeBase.distance_to_relevance(0.4) == 0.6
    assert RecipeKnowledgeBase.distance_to_relevance(1.5) == 0.0
