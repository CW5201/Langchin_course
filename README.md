# AI 私人厨师

基于 LangChain Agent + 多模态模型的智能食谱推荐系统，上传食材图片自动识别并推荐食谱。

---

## 技术栈

| 模块 | 技术 | 作用 |
|------|------|------|
| Web框架 | FastAPI | 异步高性能API服务 |
| AI框架 | LangChain | Agent调度与工具链管理 |
| 多模态模型 | qwen3-omni-flash | 识别食材图片，理解用户意图 |
| 搜索工具 | Tavily | 搜索网络食谱资源 |
| 会话存储 | SQLite + LangGraph | 持久化对话历史 |
| 前端 | Next.js | 静态部署的响应式UI |
| 对象存储 | 阿里云OSS | 上传食材图片 |

---

## 核心功能

1. **图片识别** - 上传食材照片，AI自动识别食材种类和新鲜度
2. **智能搜索** - 调用Tavily搜索匹配的食谱
3. **营养评估** - 从营养和制作难度两个维度打分排序
4. **流式输出** - SSE实时返回AI生成内容
5. **会话记忆** - SQLite持久化对话历史，支持多轮对话

---

## Agent工作流程

```
用户上传食材图片 + 输入问题
        ↓
多模态模型识别食材（qwen3-omni-flash）
        ↓
提取"当前可用食材清单"
        ↓
调用 Tavily 搜索食谱
        ↓
多维度评估与排序（营养/难度）
        ↓
输出结构化食谱推荐报告
```

---

## 快速开始

### 环境要求

- Python 3.10+
- uv（Python包管理器）

### 1. 安装依赖

```bash
# 克隆项目
git clone https://github.com/CW5201/langchin_course.git
cd langchin_course

# 安装依赖（自动创建虚拟环境）
uv sync
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env`，填入以下配置：

```env
# 阿里云 DashScope（通义千问）
DASHSCOPE_API_KEY=your_api_key
DASHSCOPE_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1

# Tavily 搜索
TAVILY_API_KEY=your_tavily_key

# 阿里云 OSS（可选，用于图片上传）
OSS_ACCESS_KEY_ID=your_access_key_id
OSS_ACCESS_KEY_SECRET=your_access_key_secret
OSS_BUCKET=your_bucket_name
```

### 3. 启动服务

```bash
uv run python -m app.main
```

访问 http://localhost:8001

---

## 项目结构

```
langchin_course/
├── app/
│   ├── main.py                # FastAPI 入口，路由与静态文件配置
│   ├── agents/
│   │   └── personal_chief.py  # AI代理核心（模型调用、工具链、会话管理）
│   ├── api/v1/
│   │   ├── chat.py            # 对话API（流式输出、历史查询、清空）
│   │   └── oss.py             # OSS上传签名URL
│   ├── models/
│   │   └── schemas.py         # Pydantic数据模型
│   ├── common/
│   │   └── logger.py          # 日志配置
│   └── static/                # Next.js编译产出的前端资源
├── frontend/                  # Next.js 前端源码
├── db/                        # SQLite会话数据
├── pyproject.toml             # uv项目配置
└── .env                       # 环境变量
```

---

## API接口

| 接口 | 方法 | 说明 |
|------|------|------|
| `/api/v1/chat/stream` | POST | 流式对话（SSE） |
| `/api/v1/chat/messages` | GET | 获取会话历史 |
| `/api/v1/chat/messages` | DELETE | 清空会话历史 |
| `/api/v1/oss/presign` | GET | 获取OSS上传签名URL |

---

## 配置说明

| 变量 | 说明 |
|------|------|
| `DASHSCOPE_API_KEY` | 阿里云DashScope API密钥 |
| `DASHSCOPE_BASE_URL` | DashScope兼容OpenAI接口地址 |
| `TAVILY_API_KEY` | Tavily搜索API密钥 |
| `OSS_ACCESS_KEY_ID` | 阿里云AccessKey ID |
| `OSS_ACCESS_KEY_SECRET` | 阿里云AccessKey Secret |
| `OSS_BUCKET` | OSS Bucket名称 |

---

## License

MIT
