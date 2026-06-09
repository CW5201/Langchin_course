"""
AI 私人厨师 - FastAPI 应用入口

职责：
1. 初始化 FastAPI 应用实例
2. 配置 CORS 中间件
3. 挂载 API 路由（对话、OSS上传）
4. 挂载前端静态资源（Next.js 编译产出）
5. 提供 SPA fallback 路由
"""

import os

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import chat
from app.api.v1 import oss
from app.common.logger import setup_logging

# 初始化日志配置
setup_logging()

# 创建 FastAPI 应用实例
app = FastAPI(
    title="AI 私人厨师 API",
    description="上传食材图片，智能识别并推荐食谱",
    version="0.1.0"
)

# 配置跨域资源共享 (CORS)
# 允许所有来源访问，生产环境建议限制具体域名
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载 API 路由
app.include_router(chat.router, prefix="/api/v1", tags=["对话"])
app.include_router(oss.router, prefix="/api/v1", tags=["OSS上传"])

# 挂载前端静态资源（Next.js 编译产出）
static_dir = os.path.join(os.path.dirname(__file__), "static")
if os.path.exists(static_dir):
    app.mount("/", StaticFiles(directory=static_dir, html=True), name="static")


@app.get("/{path:path}", include_in_schema=False)
async def serve_frontend(path: str):
    """SPA fallback 路由 - 非 API 请求返回 index.html"""
    if path.startswith("api/"):
        from fastapi.responses import JSONResponse
        return JSONResponse({"error": "Not Found"}, status_code=404)

    file_path = os.path.join(static_dir, path)
    if os.path.isfile(file_path):
        return FileResponse(file_path)

    index_path = os.path.join(static_dir, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)

    return {"message": "AI 私人厨师上线了~", "status": "ok"}


if __name__ == "__main__":
    import uvicorn
    # 启动命令：uv run python -m app.main
    uvicorn.run("app.main:app", host="127.0.0.1", port=8001, reload=True)
