"""
AI 私人厨师 - 对话 API 路由

提供以下接口：
1. POST /chat/stream - 流式对话（SSE）
2. GET /chat/messages - 获取会话历史
3. DELETE /chat/messages - 清空会话历史
"""

from fastapi import APIRouter
from app.models.schemas import ChatRequest
from fastapi.responses import StreamingResponse
from app.agents.personal_chief import search_recipes, get_messages, clear_messages

router = APIRouter()


@router.post("/chat/stream")
async def chat_endpoint(request: ChatRequest):
    """
    流式对话接口 - 使用 Server-Sent Events (SSE) 实时返回 AI 生成内容

    Request Body:
        message: 用户输入的问题
        image_url: 食材图片 URL（可选）
        thread_id: 会话线程 ID
    """
    return StreamingResponse(
        search_recipes(request.message, request.image_url, request.thread_id),
        media_type="text/event-stream"
    )


@router.get("/chat/messages")
async def get_chat_messages(thread_id: str):
    """
    获取会话历史消息

    Query Params:
        thread_id: 会话线程 ID

    Returns:
        {"messages": [{"role": "user/assistant", "content": "..."}]}
    """
    messages = get_messages(thread_id)
    return {"messages": messages}


@router.delete("/chat/messages")
async def clear_chat_messages(thread_id: str):
    """
    清空指定会话的历史消息

    Query Params:
        thread_id: 会话线程 ID

    Returns:
        {"success": True}
    """
    clear_messages(thread_id)
    return {"success": True}
