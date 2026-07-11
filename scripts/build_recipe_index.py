from dotenv import load_dotenv

from app.rag import RecipeKnowledgeBase


def main() -> None:
    load_dotenv()
    knowledge_base = RecipeKnowledgeBase()
    document_count = knowledge_base.rebuild()
    print(f"Recipe index rebuilt successfully: {document_count} recipe documents")
    print(f"Persist directory: {knowledge_base.persist_directory}")


if __name__ == "__main__":
    main()
