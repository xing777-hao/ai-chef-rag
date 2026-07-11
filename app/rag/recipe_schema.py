from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field, model_validator


Difficulty = Literal["简单", "中等", "进阶"]
ReviewStatus = Literal["automated_rule_validated", "human_reviewed"]


class RecipeIngredientRecord(BaseModel):
    name: str = Field(min_length=1, max_length=40)
    amount: float = Field(gt=0, le=5000)
    unit: str = Field(min_length=1, max_length=10)
    preparation: str | None = Field(default=None, max_length=80)
    optional: bool = False


class RecipeStepRecord(BaseModel):
    order: int = Field(ge=1, le=30)
    instruction: str = Field(min_length=6, max_length=300)
    duration_minutes: int | None = Field(default=None, ge=1, le=240)


class RecipeSourceRecord(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    license: str = Field(min_length=1, max_length=40)
    url: str | None = None
    attribution: str | None = None


class RecipeRecord(BaseModel):
    recipe_id: str = Field(pattern=r"^CNR\d{4}$")
    title: str = Field(min_length=2, max_length=40)
    aliases: list[str] = Field(default_factory=list, max_length=8)
    cuisine: str = Field(min_length=2, max_length=20)
    category: str = Field(min_length=2, max_length=20)
    cooking_methods: list[str] = Field(min_length=1, max_length=4)
    flavors: list[str] = Field(min_length=1, max_length=5)
    difficulty: Difficulty
    servings: int = Field(ge=1, le=20)
    prep_minutes: int = Field(ge=1, le=240)
    cook_minutes: int = Field(ge=1, le=600)
    total_minutes: int = Field(ge=2, le=720)
    ingredients: list[RecipeIngredientRecord] = Field(min_length=3, max_length=30)
    steps: list[RecipeStepRecord] = Field(min_length=4, max_length=30)
    dietary_tags: list[str] = Field(default_factory=list, max_length=10)
    allergens: list[str] = Field(default_factory=list, max_length=10)
    safety_notes: list[str] = Field(default_factory=list, max_length=8)
    search_keywords: list[str] = Field(default_factory=list, max_length=30)
    source: RecipeSourceRecord
    review_status: ReviewStatus = "automated_rule_validated"
    version: str = "1.0"

    @model_validator(mode="after")
    def validate_internal_consistency(self) -> "RecipeRecord":
        if self.total_minutes != self.prep_minutes + self.cook_minutes:
            raise ValueError("total_minutes must equal prep_minutes + cook_minutes")

        expected_orders = list(range(1, len(self.steps) + 1))
        actual_orders = [step.order for step in self.steps]
        if actual_orders != expected_orders:
            raise ValueError("step order must be contiguous and start at 1")

        ingredient_names = [item.name.strip() for item in self.ingredients]
        if len(set(ingredient_names)) != len(ingredient_names):
            raise ValueError("ingredient names must be unique within a recipe")
        return self

    def to_retrieval_text(self) -> str:
        aliases = "、".join(self.aliases) if self.aliases else "无"
        ingredients = "\n".join(
            f"- {item.name}：{item.amount:g}{item.unit}"
            + (f"，{item.preparation}" if item.preparation else "")
            + ("（可选）" if item.optional else "")
            for item in self.ingredients
        )
        steps = "\n".join(
            f"{step.order}. {step.instruction}"
            + (f"（约{step.duration_minutes}分钟）" if step.duration_minutes else "")
            for step in self.steps
        )
        safety = "；".join(self.safety_notes) if self.safety_notes else "无特殊提示"
        return (
            f"# {self.title}\n"
            f"别名：{aliases}\n"
            f"菜系：{self.cuisine}\n"
            f"分类：{self.category}\n"
            f"做法：{'、'.join(self.cooking_methods)}\n"
            f"口味：{'、'.join(self.flavors)}\n"
            f"难度：{self.difficulty}\n"
            f"份量：{self.servings}人份\n"
            f"时间：准备{self.prep_minutes}分钟，烹饪{self.cook_minutes}分钟，"
            f"共{self.total_minutes}分钟\n"
            f"饮食标签：{'、'.join(self.dietary_tags) or '无'}\n"
            f"过敏原：{'、'.join(self.allergens) or '无'}\n"
            f"检索关键词：{'、'.join(self.search_keywords)}\n\n"
            f"## 食材\n{ingredients}\n\n"
            f"## 制作步骤\n{steps}\n\n"
            f"## 安全提示\n{safety}"
        )
