"""
AI 私人厨师 - 代理核心逻辑

职责：
1. 初始化多模态模型（qwen3-omni-flash）
2. 配置 Tavily 搜索工具
3. 创建 LangChain Agent（带系统提示词和会话记忆）
4. 提供流式对话、会话历史查询、清空等接口
"""

from langchain.chat_models import init_chat_model
from langchain_core.messages import HumanMessage, AIMessageChunk, AIMessage
from langchain_tavily import TavilySearch
from langchain.agents import create_agent
from app.common.logger import logger
import os
from langgraph.checkpoint.sqlite import SqliteSaver
import sqlite3

from dotenv import load_dotenv

load_dotenv()

# ==================== 工具配置 ====================

# Tavily 搜索工具 - 用于搜索网络食谱资源
tavily = TavilySearch(
    max_results=5,  # 最多返回5条搜索结果
    topic="general"
)

# ==================== 模型配置 ====================

# 多模态模型 - 支持图片和文本输入
# 使用阿里云 DashScope 的 qwen3-omni-flash 模型
model = init_chat_model(
    model="qwen3-omni-flash",
    model_provider="openai",  # 使用 OpenAI 兼容接口
    base_url=os.getenv("DASHSCOPE_BASE_URL"),
    api_key=os.getenv("DASHSCOPE_API_KEY")
)

# ==================== 会话存储 ====================

# SQLite 持久化存储 - 保存对话历史
# check_same_thread=False 允许多线程访问
checkpointer = SqliteSaver(sqlite3.connect("db/personal_chief.db", check_same_thread=False))
checkpointer.setup()  # 自动建表

# ==================== Agent 配置 ====================

# Agent 系统提示词 - 定义 AI 私人厨师的角色和工作流程
system_prompt = """
你是一名私人厨师。收到用户提供的食材照片或清单后，请按以下流程操作：
1.识别和评估食材：若用户提供照片，首先辨识所有可见食材。基于食材的外观状态，评估其新鲜度与可用量，整理出一份"当前可用食材清单"。
2.智能食谱检索：优先调用 web_search 工具，以"可用食材清单"为核心关键词，查找可行菜谱。
3.多维度评估与排序：从营养价值和制作难度两个维度对检索到的候选食谱进行量化打分，并根据得分排序，制作简单且营养丰富的排名靠前。
4.结构化方案输出：把排序后的食谱整理为一份结构清晰的建议报告，要包含食谱信息、得分、推荐理由、食谱的参考图片，帮助用户快速做出决策。

请严格按照流程，优先调用 web_search 工具搜索食谱，搜索不到的情况下才能自己发挥。
"""

# 创建 Agent - 组合模型、工具、记忆和提示词
agent = create_agent(
    model=model,
    tools=[tavily],
    checkpointer=checkpointer,
    system_prompt=system_prompt
)


# ==================== 核心函数 ====================

async def search_recipes(prompt: str, image: str, thread_id: str):
    """
    流式调用 Agent 搜索食谱

    Args:
        prompt: 用户输入的问题
        image: 食材图片 URL（可选）
        thread_id: 会话线程 ID，用于保持对话上下文

    Yields:
        str: AI 生成的内容片段（流式输出）
    """
    logger.info(f"[用户]: {prompt}, image: {image}, thread_id: {thread_id}")
    try:
        # 根据是否有图片，构造不同格式的消息
        if not image or image.strip() == "":
            # 纯文本消息
            message = HumanMessage(content=prompt)
        else:
            # 多模态消息（图片 + 文本）
            message = HumanMessage(content=[
                {"type": "image", "url": image},
                {"type": "text", "text": prompt}
            ])

        # 流式调用 Agent，逐块返回生成内容
        for chunk, metadata in agent.stream(
            {"messages": [message]},
            {"configurable": {"thread_id": thread_id}},
            stream_mode="messages"
        ):
            # 只处理 AI 生成的消息块
            if isinstance(chunk, AIMessageChunk) and chunk.content:
                yield chunk.content

    except Exception as e:
        logger.error(f"\n[错误]: {str(e)}")
        yield "信息检索失败，试试看手动输入食物列表？"


def clear_messages(thread_id: str):
    """
    清空指定会话的历史消息

    Args:
        thread_id: 会话线程 ID
    """
    logger.info(f"清空历史消息，thread_id: {thread_id}")
    checkpointer.delete_thread(thread_id)


def get_messages(thread_id: str) -> list[dict[str, str]]:
    """
    获取指定会话的历史消息

    Args:
        thread_id: 会话线程 ID

    Returns:
        list: 消息列表，格式为 [{"role": "user/assistant", "content": "..."}]
    """
    logger.info(f"获取历史消息，thread_id: {thread_id}")

    # 从 SQLite 获取 checkpoint 数据
    checkpoint = checkpointer.get({"configurable": {"thread_id": thread_id}})

    if not checkpoint:
        return []

    # 提取消息列表
    channel_values = checkpoint.get("channel_values")
    if not channel_values:
        return []

    messages = channel_values.get("messages", [])
    if not messages:
        return []

    # 转换为前端需要的格式
    result = []
    for msg in messages:
        if not msg.content:
            continue

        if isinstance(msg, HumanMessage):
            result.append({"role": "user", "content": msg.content})
        elif isinstance(msg, AIMessage):
            result.append({"role": "assistant", "content": msg.content})

    return result
