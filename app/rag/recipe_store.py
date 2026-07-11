from __future__ import annotations

import hashlib
import json
import os
from functools import lru_cache
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from app.rag.recipe_schema import RecipeRecord


PROJECT_ROOT = Path(__file__).resolve().parents[2]


def _resolve_project_path(env_name: str, default: str) -> Path:
    path = Path(os.getenv(env_name, default))
    return path if path.is_absolute() else PROJECT_ROOT / path


def create_dashscope_embeddings() -> Embeddings:
    api_key = os.getenv("DASHSCOPE_API_KEY")
    if not api_key:
        raise RuntimeError("DASHSCOPE_API_KEY is required to build or query the recipe index")

    base_url = os.getenv(
        "DASHSCOPE_EMBEDDING_BASE_URL",
        os.getenv(
            "DASHSCOPE_BASE_URL",
            "https://dashscope.aliyuncs.com/compatible-mode/v1",
        ),
    )

    return OpenAIEmbeddings(
        model=os.getenv("DASHSCOPE_EMBEDDING_MODEL", "text-embedding-v4"),
        dimensions=int(os.getenv("DASHSCOPE_EMBEDDING_DIMENSIONS", "1024")),
        base_url=base_url,
        api_key=api_key,
        chunk_size=10,
        check_embedding_ctx_length=False,
    )


class RecipeKnowledgeBase:
    """Build and query the local recipe vector index."""

    def __init__(
        self,
        embeddings: Embeddings | None = None,
        knowledge_dir: Path | None = None,
        persist_directory: Path | None = None,
        collection_name: str | None = None,
    ) -> None:
        self.embeddings = embeddings or create_dashscope_embeddings()
        self.knowledge_dir = knowledge_dir or _resolve_project_path(
            "RAG_KNOWLEDGE_DIR", "knowledge/recipes"
        )
        configured_dataset = os.getenv("RAG_RECIPE_DATASET")
        self.dataset_path = (
            _resolve_project_path("RAG_RECIPE_DATASET", configured_dataset)
            if configured_dataset
            else self.knowledge_dir / "recipes.jsonl"
        )
        self.persist_directory = persist_directory or _resolve_project_path(
            "RAG_CHROMA_DIR", "db/chroma"
        )
        self.collection_name = collection_name or os.getenv(
            "RAG_COLLECTION", "ai_chef_recipes"
        )
        self._store: Chroma | None = None

    def _new_store(self) -> Chroma:
        self.persist_directory.mkdir(parents=True, exist_ok=True)
        return Chroma(
            collection_name=self.collection_name,
            embedding_function=self.embeddings,
            persist_directory=str(self.persist_directory),
            collection_configuration={"hnsw": {"space": "cosine"}},
            relevance_score_fn=self.distance_to_relevance,
        )

    @property
    def store(self) -> Chroma:
        if self._store is None:
            self._store = self._new_store()
        return self._store

    def load_documents(self) -> list[Document]:
        if not self.knowledge_dir.exists():
            raise FileNotFoundError(f"Knowledge directory not found: {self.knowledge_dir}")

        if self.dataset_path.exists():
            return self._load_structured_recipes()

        documents: list[Document] = []
        for path in sorted(self.knowledge_dir.glob("*.md")):
            content = path.read_text(encoding="utf-8").strip()
            if not content:
                continue

            first_line = content.splitlines()[0]
            title = first_line.removeprefix("# ").strip() or path.stem
            documents.append(
                Document(
                    page_content=content,
                    metadata={
                        "title": title,
                        "source": path.name,
                        "source_path": str(path.relative_to(PROJECT_ROOT)),
                    },
                )
            )

        if not documents:
            raise RuntimeError(f"No Markdown recipe documents found in {self.knowledge_dir}")

        splitter = RecursiveCharacterTextSplitter(
            chunk_size=int(os.getenv("RAG_CHUNK_SIZE", "800")),
            chunk_overlap=int(os.getenv("RAG_CHUNK_OVERLAP", "120")),
            separators=["\n## ", "\n### ", "\n\n", "\n", "。", "；", "，", " "],
        )
        return splitter.split_documents(documents)

    def _load_structured_recipes(self) -> list[Document]:
        documents: list[Document] = []
        with self.dataset_path.open("r", encoding="utf-8") as source_file:
            for line_number, line in enumerate(source_file, start=1):
                if not line.strip():
                    continue
                try:
                    recipe = RecipeRecord.model_validate(json.loads(line))
                except Exception as exc:
                    raise ValueError(
                        f"Invalid recipe at {self.dataset_path}:{line_number}: {exc}"
                    ) from exc

                source = f"{self.dataset_path.name}#{recipe.recipe_id}"
                documents.append(
                    Document(
                        page_content=recipe.to_retrieval_text(),
                        metadata={
                            "recipe_id": recipe.recipe_id,
                            "title": recipe.title,
                            "source": source,
                            "source_path": str(self.dataset_path.relative_to(PROJECT_ROOT)),
                            "cuisine": recipe.cuisine,
                            "category": recipe.category,
                            "difficulty": recipe.difficulty,
                            "total_minutes": recipe.total_minutes,
                            "methods": "、".join(recipe.cooking_methods),
                            "flavors": "、".join(recipe.flavors),
                            "review_status": recipe.review_status,
                        },
                    )
                )

        if not documents:
            raise RuntimeError(f"No recipes found in {self.dataset_path}")
        return documents

    def rebuild(self) -> int:
        documents = self.load_documents()

        # Recreating the collection prevents duplicate chunks on repeated builds.
        self.store.delete_collection()
        self._store = self._new_store()

        ids = [
            hashlib.sha256(
                f"{doc.metadata['source']}:{doc.page_content}".encode("utf-8")
            ).hexdigest()
            for doc in documents
        ]
        self.store.add_documents(documents=documents, ids=ids)
        return len(documents)

    def count(self) -> int:
        return self.store._collection.count()

    @staticmethod
    def distance_to_relevance(distance: float) -> float:
        """Convert cosine distance to a stable relevance value in [0, 1]."""
        return max(0.0, min(1.0, 1.0 - float(distance)))

    def search(
        self,
        query: str,
        k: int | None = None,
        score_threshold: float | None = None,
    ) -> list[tuple[Document, float]]:
        if not query.strip() or self.count() == 0:
            return []

        top_k = k or int(os.getenv("RAG_TOP_K", "4"))
        threshold = (
            score_threshold
            if score_threshold is not None
            else float(os.getenv("RAG_SCORE_THRESHOLD", "0.25"))
        )
        fetch_k = min(self.count(), max(top_k * 4, top_k))
        raw_results = self.store.similarity_search_with_score(query, k=fetch_k)

        results: list[tuple[Document, float]] = []
        seen_recipes: set[str] = set()
        for document, distance in raw_results:
            relevance = self.distance_to_relevance(distance)
            if relevance < threshold:
                continue
            recipe_key = str(
                document.metadata.get("recipe_id")
                or document.metadata.get("source")
                or document.page_content
            )
            if recipe_key in seen_recipes:
                continue
            seen_recipes.add(recipe_key)
            results.append((document, relevance))
            if len(results) >= top_k:
                break
        return results

    @staticmethod
    def format_results(results: list[tuple[Document, float]]) -> str:
        if not results:
            return "本地菜谱知识库没有检索到相关内容。"

        sections = []
        for index, (document, score) in enumerate(results, start=1):
            title = document.metadata.get("title", "未命名菜谱")
            source = document.metadata.get("source", "unknown")
            sections.append(
                f"### 检索结果 {index}: {title}\n"
                f"来源: 本地知识库/{source}\n"
                f"相关度: {score:.3f}\n"
                f"{document.page_content}"
            )
        return "\n\n".join(sections)


@lru_cache(maxsize=1)
def get_recipe_knowledge_base() -> RecipeKnowledgeBase:
    return RecipeKnowledgeBase()
