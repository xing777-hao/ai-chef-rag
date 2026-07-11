import argparse

from dotenv import load_dotenv

from app.rag import RecipeKnowledgeBase


def main() -> None:
    parser = argparse.ArgumentParser(description="Query the local recipe RAG index")
    parser.add_argument("query", help="Ingredients and cooking constraints")
    parser.add_argument("--top-k", type=int, default=4)
    args = parser.parse_args()

    load_dotenv()
    knowledge_base = RecipeKnowledgeBase()
    results = knowledge_base.search(args.query, k=args.top_k)
    print(knowledge_base.format_results(results))


if __name__ == "__main__":
    main()

