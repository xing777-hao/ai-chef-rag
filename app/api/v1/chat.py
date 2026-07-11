from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse

from app.agents.ingredient_detector import detect_ingredients
from app.agents.personal_chief import (
    clear_messages,
    get_messages,
    list_threads,
    stream_recipe_events,
)
from app.models.schemas import (
    ChatRequest,
    IngredientDetection,
    IngredientDetectionRequest,
)
from app.rag import get_recipe_knowledge_base


router = APIRouter()


@router.get("/system/status")
async def system_status():
    try:
        chunk_count = get_recipe_knowledge_base().count()
        return {
            "status": "ok",
            "rag_ready": chunk_count > 0,
            "recipe_chunks": chunk_count,
        }
    except Exception:
        return {
            "status": "degraded",
            "rag_ready": False,
            "recipe_chunks": 0,
        }


@router.post("/ingredients/detect", response_model=IngredientDetection)
async def detect_ingredient_endpoint(request: IngredientDetectionRequest):
    try:
        return await detect_ingredients(request.image_url, request.hint)
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"食材识别失败: {exc}",
        ) from exc


@router.post("/chat/stream")
async def chat_endpoint(request: ChatRequest):
    return StreamingResponse(
        stream_recipe_events(
            request.message,
            request.image_url,
            request.thread_id,
            request.confirmed_ingredients,
        ),
        media_type="application/x-ndjson",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


@router.get("/chat/threads")
async def get_chat_threads():
    return {"threads": list_threads()}


@router.get("/chat/messages")
async def get_chat_messages(thread_id: str):
    return {"messages": get_messages(thread_id)}


@router.delete("/chat/messages")
async def clear_chat_messages(thread_id: str):
    clear_messages(thread_id)
    return {"success": True}


@router.delete("/chat/threads/{thread_id}")
async def delete_chat_thread(thread_id: str):
    clear_messages(thread_id)
    return {"success": True}
