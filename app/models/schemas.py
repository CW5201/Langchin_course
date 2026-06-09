"""
AI 私人厨师 - 数据模型定义

使用 Pydantic 定义 API 请求的数据结构，实现自动参数验证。
"""

from typing import Optional
from pydantic import BaseModel


class ChatRequest(BaseModel):
    """
    对话请求模型

    Attributes:
        message: 用户输入的问题
        image_url: 食材图片 URL（可选，支持多模态输入）
        thread_id: 会话线程 ID，用于保持对话上下文
    """
    message: str
    image_url: Optional[str] = None
    thread_id: str
