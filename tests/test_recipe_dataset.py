import json
from pathlib import Path

from app.rag.recipe_schema import RecipeRecord


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATASET_PATH = PROJECT_ROOT / "knowledge" / "recipes" / "recipes.jsonl"
EVAL_PATH = PROJECT_ROOT / "knowledge" / "evaluation" / "recipe_retrieval_eval.jsonl"


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def test_recipe_dataset_has_exactly_300_valid_unique_recipes() -> None:
    rows = load_jsonl(DATASET_PATH)
    recipes = [RecipeRecord.model_validate(row) for row in rows]

    assert len(recipes) == 300
    assert len({recipe.recipe_id for recipe in recipes}) == 300
    assert len({recipe.title for recipe in recipes}) == 300
    assert all(recipe.source.license == "CC0-1.0" for recipe in recipes)


def test_retrieval_evaluation_set_references_existing_recipes() -> None:
    recipe_ids = {row["recipe_id"] for row in load_jsonl(DATASET_PATH)}
    cases = load_jsonl(EVAL_PATH)

    assert len(cases) == 100
    assert len({case["case_id"] for case in cases}) == 100
    assert all(set(case["expected_recipe_ids"]).issubset(recipe_ids) for case in cases)
