"""
AI 私人厨师 - OSS 上传签名 URL 接口

提供以下接口：
1. GET /oss/presign - 获取阿里云 OSS 上传签名 URL

前端使用签名 URL 直接上传文件到 OSS，无需经过后端服务器。
"""

import os
from datetime import timedelta

from dotenv import load_dotenv
from fastapi import APIRouter

load_dotenv()

router = APIRouter()

# OSS 配置
OSS_ENDPOINT = os.getenv("OSS_ENDPOINT", "oss-cn-beijing.aliyuncs.com")
OSS_BUCKET = os.getenv("OSS_BUCKET")


@router.get("/oss/presign")
def get_presign_url(filename: str):
    """
    获取 OSS 上传签名 URL

    前端拿到签名 URL 后，直接 PUT 文件到 OSS，无需经过后端。

    Query Params:
        filename: 文件名（如 "1780916916451.png"）

    Returns:
        {
            "uploadUrl": "签名 URL",
            "contentType": "Content-Type",
            "accessUrl": "文件访问地址"
        }
    """
    import alibabacloud_oss_v2 as oss
    from fastapi import HTTPException

    # 检查 OSS 凭证是否配置
    if not os.getenv("OSS_ACCESS_KEY_ID") or not os.getenv("OSS_ACCESS_KEY_SECRET"):
        return {"uploadUrl": "", "contentType": "", "accessUrl": "", "message": "OSS not configured"}

    # 创建 OSS 客户端
    credentials_provider = oss.credentials.EnvironmentVariableCredentialsProvider()
    cfg = oss.config.load_default()
    cfg.credentials_provider = credentials_provider
    cfg.region = "cn-beijing"
    client = oss.Client(cfg)

    # 根据文件扩展名判断 Content-Type
    content_type_map = {
        "jpg": "image/jpeg",
        "jpeg": "image/jpeg",
        "png": "image/png",
        "gif": "image/gif",
        "webp": "image/webp",
    }
    ext = filename.split(".")[-1].lower() if "." in filename else "jpg"
    content_type = content_type_map.get(ext, "application/octet-stream")

    # 生成签名 URL（有效期 1 小时）
    pre_result = client.presign(
        oss.PutObjectRequest(
            bucket=OSS_BUCKET,
            key=filename,
            content_type=content_type,
        ),
        expires=timedelta(seconds=3600),
    )

    return {
        "uploadUrl": pre_result.url.strip('"'),
        "contentType": content_type,
        "accessUrl": f"https://{OSS_BUCKET}.{OSS_ENDPOINT}/{filename}",
    }
