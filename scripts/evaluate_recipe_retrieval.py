from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path
from typing import Any, Callable

from dotenv import load_dotenv


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "knowledge" / "recipes" / "recipes.jsonl"
EVAL_PATH = PROJECT_ROOT / "knowledge" / "evaluation" / "recipe_retrieval_eval.jsonl"
REPORT_DIR = PROJECT_ROOT / "reports"


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8") as source:
        return [json.loads(line) for line in source if line.strip()]


def char_bigrams(text: str) -> set[str]:
    compact = "".join(character for character in text if not character.isspace())
    return {compact[index : index + 2] for index in range(max(0, len(compact) - 1))}


def lexical_retriever(recipes: list[dict[str, Any]]) -> Callable[[str, int], list[tuple[str, float]]]:
    indexed = []
    for recipe in recipes:
        ingredient_names = [item["name"] for item in recipe["ingredients"]]
        searchable = " ".join(
            [recipe["title"], *recipe["search_keywords"], *ingredient_names]
        )
        indexed.append(
            {
                "recipe_id": recipe["recipe_id"],
                "searchable": searchable,
                "ingredients": ingredient_names,
                "bigrams": char_bigrams(searchable),
            }
        )

    def retrieve(query: str, k: int) -> list[tuple[str, float]]:
        query_bigrams = char_bigrams(query)
        scored = []
        for item in indexed:
            exact_hits = sum(1 for name in item["ingredients"] if name in query)
            title_hit = 1 if item["searchable"].split(" ", 1)[0] in query else 0
            overlap = len(query_bigrams & item["bigrams"])
            union = len(query_bigrams | item["bigrams"]) or 1
            score = exact_hits * 4.0 + title_hit * 6.0 + overlap / union
            scored.append((item["recipe_id"], score))
        return sorted(scored, key=lambda item: (-item[1], item[0]))[:k]

    return retrieve


def vector_retriever() -> Callable[[str, int], list[tuple[str, float]]]:
    from app.rag import RecipeKnowledgeBase

    knowledge_base = RecipeKnowledgeBase()

    def retrieve(query: str, k: int) -> list[tuple[str, float]]:
        return [
            (str(document.metadata.get("recipe_id", "")), score)
            for document, score in knowledge_base.search(
                query,
                k=k,
                score_threshold=0.0,
            )
        ]

    return retrieve


def evaluate(
    cases: list[dict[str, Any]],
    retrieve: Callable[[str, int], list[tuple[str, float]]],
    *,
    max_k: int = 5,
) -> dict[str, Any]:
    hits = {1: 0, 3: 0, 5: 0}
    reciprocal_rank_sum = 0.0
    no_result_count = 0
    score_values: list[float] = []
    failures: list[dict[str, Any]] = []
    segments: dict[str, dict[str, float]] = defaultdict(
        lambda: {"cases": 0, "hit_at_5": 0, "reciprocal_rank_sum": 0.0}
    )

    for case in cases:
        expected = set(case["expected_recipe_ids"])
        results = retrieve(case["query"], max_k)
        retrieved_ids = [recipe_id for recipe_id, _ in results]
        score_values.extend(score for _, score in results)
        if not results:
            no_result_count += 1

        rank = next(
            (index for index, recipe_id in enumerate(retrieved_ids, start=1) if recipe_id in expected),
            None,
        )
        if rank is not None:
            reciprocal_rank_sum += 1.0 / rank
        for k in hits:
            if expected.intersection(retrieved_ids[:k]):
                hits[k] += 1

        segment = str(case.get("segment") or "unknown")
        segments[segment]["cases"] += 1
        if rank is not None and rank <= 5:
            segments[segment]["hit_at_5"] += 1
            segments[segment]["reciprocal_rank_sum"] += 1.0 / rank

        if rank is None or rank > 5:
            failures.append(
                {
                    "case_id": case["case_id"],
                    "query": case["query"],
                    "expected_recipe_ids": sorted(expected),
                    "retrieved_recipe_ids": retrieved_ids,
                }
            )

    case_count = len(cases)
    segment_metrics = {}
    for segment, values in sorted(segments.items()):
        count = int(values["cases"])
        segment_metrics[segment] = {
            "cases": count,
            "recall_at_5": round(values["hit_at_5"] / count, 4),
            "mrr": round(values["reciprocal_rank_sum"] / count, 4),
        }

    return {
        "status": "completed",
        "case_count": case_count,
        "metrics": {
            "recall_at_1": round(hits[1] / case_count, 4),
            "recall_at_3": round(hits[3] / case_count, 4),
            "recall_at_5": round(hits[5] / case_count, 4),
            "mrr": round(reciprocal_rank_sum / case_count, 4),
            "no_result_rate": round(no_result_count / case_count, 4),
        },
        "score_range": {
            "minimum": round(min(score_values), 6) if score_values else None,
            "maximum": round(max(score_values), 6) if score_values else None,
        },
        "segments": segment_metrics,
        "failed_case_count": len(failures),
        "failed_cases": failures[:30],
    }


def main() -> None:
    load_dotenv()
    parser = argparse.ArgumentParser(description="Evaluate recipe retrieval quality")
    parser.add_argument("--mode", choices=["lexical", "vector"], default="lexical")
    parser.add_argument("--limit", type=int, default=None)
    args = parser.parse_args()

    cases = load_jsonl(EVAL_PATH)
    if args.limit is not None:
        cases = cases[: args.limit]
    if not cases:
        raise RuntimeError("No evaluation cases were loaded")

    if args.mode == "lexical":
        recipes = load_jsonl(DATASET_PATH)
        retrieve = lexical_retriever(recipes)
    else:
        retrieve = vector_retriever()

    report = evaluate(cases, retrieve)
    report.update(
        {
            "mode": args.mode,
            "dataset": str(DATASET_PATH.relative_to(PROJECT_ROOT)),
            "evaluation_set": str(EVAL_PATH.relative_to(PROJECT_ROOT)),
        }
    )
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = REPORT_DIR / f"rag_evaluation_{args.mode}.json"
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["metrics"], ensure_ascii=False, indent=2))
    print(f"Report: {output_path}")


if __name__ == "__main__":
    main()
