from __future__ import annotations

from langchain_core.messages import HumanMessage

from app.agents.model_factory import create_chat_model
from app.common.logger import logger
from app.models.schemas import IngredientDetection


_detector = create_chat_model().with_structured_output(
    IngredientDetection,
    method="function_calling",
)


async def detect_ingredients(image_url: str, hint: str = "") -> IngredientDetection:
    """Identify visible ingredients without making food-safety claims."""
    instruction = (
        "识别图片中清晰可见、可以用于烹饪的食材。"
        "使用常见中文名称，无法确定的食材降低 confidence 并写入 notes。"
        "不要仅凭图片断言食材新鲜、安全或可以食用。"
    )
    if hint.strip():
        instruction += f"\n用户补充信息：{hint.strip()}"

    message = HumanMessage(
        content=[
            {"type": "image_url", "image_url": {"url": image_url}},
            {"type": "text", "text": instruction},
        ]
    )

    logger.info("Detecting ingredients from uploaded image")
    result = await _detector.ainvoke([message])
    if isinstance(result, IngredientDetection):
        return result
    return IngredientDetection.model_validate(result)
