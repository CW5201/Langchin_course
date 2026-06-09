"""
AI 私人厨师 - 日志配置

提供统一的日志记录功能，支持控制台输出。
"""

import logging
import sys

# 日志格式：时间 - 级别 - 模块名 - 消息
LOG_FORMAT = "%(asctime)s - %(levelname)s - %(name)s - %(message)s"


def setup_logging():
    """初始化日志配置"""
    logging.basicConfig(
        level=logging.INFO,
        format=LOG_FORMAT,
        handlers=[
            logging.StreamHandler(sys.stdout),  # 输出到控制台
        ]
    )


# 全局 logger 实例
logger = logging.getLogger("personal_chief")
