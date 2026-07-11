# AI 私厨：多模态 Agent 与 RAG 菜谱系统

AI 私厨是一个面向家庭烹饪场景的多模态 Agent 应用。用户可以直接描述现有食材和烹饪要求，也可以上传食材图片；系统会优先从本地结构化菜谱知识库检索可靠内容，本地资料不足时再通过联网搜索补充，最终返回包含定量食材、烹饪步骤、安全提示和来源引用的结构化菜谱。

项目覆盖了从知识库建设、向量检索、Agent 工具调用、结构化输出到 React 前端交互和离线评测的完整链路，适合作为 RAG、Agent 和 AI 应用工程实践项目。

## 界面预览

![AI 私厨前端工作台](./docs/images/ai-chef-ui-preview.png)

主界面集成了历史会话、本地知识库状态、快捷烹饪偏好、多模态食材输入和流式菜谱生成。

## 功能特性

- **多模态食材识别**：支持上传食材图片，通过视觉模型输出结构化识别结果。
- **人工确认闭环**：图片识别结果允许用户增删修改，确认后的食材才会进入 RAG 检索。
- **本地 RAG 优先**：使用 300 道结构化中文菜谱、通义千问 Embedding 和 Chroma 完成语义检索。
- **联网搜索兜底**：本地知识不足或检索异常时，通过 Tavily 搜索公开菜谱页面。
- **结构化菜谱输出**：使用 Pydantic 约束菜名、用量、步骤、时间、份量、安全提示和来源。
- **来源可追踪**：统一管理本地菜谱和网页来源，并过滤未经过工具返回的来源 ID。
- **流式交互**：后端通过 NDJSON 发送处理阶段、引用来源和最终结果，前端支持停止生成。
- **多轮会话**：使用 LangGraph SQLite checkpoint 和独立聊天历史数据库保存会话状态。
- **可重复评测**：提供 100 条检索评测集、词法基线、真实向量评测和自动化测试。

## 系统流程

```mermaid
flowchart TD
    U["用户输入文字或上传图片"] --> FE["Next.js / React 前端"]
    FE -->|图片| OSS["阿里云 OSS 预签名上传"]
    OSS --> VLM["多模态模型识别食材"]
    VLM --> REVIEW["用户确认或修正食材"]
    REVIEW --> API["FastAPI 流式接口"]
    FE -->|文字需求| API
    API --> AGENT["LangChain Agent / LangGraph Runtime"]
    AGENT --> LOCAL["search_recipe_knowledge"]
    LOCAL --> EMB["text-embedding-v4"]
    EMB --> CHROMA["Chroma：300 道本地菜谱"]
    LOCAL -->|found=true| OUTPUT["ChefResponse 结构化结果"]
    LOCAL -->|found=false 或异常| WEB["Tavily web_search"]
    WEB --> OUTPUT
    OUTPUT --> VERIFY["来源 ID 校验"]
    VERIFY --> STREAM["NDJSON 事件流"]
    STREAM --> FE
```

### 文本请求

1. 前端将用户问题、会话 ID 和已确认食材发送到 `/api/v1/chat/stream`。
2. Agent 首先调用 `search_recipe_knowledge` 查询本地知识库。
3. 查询由 `text-embedding-v4` 转换为向量，在 Chroma 中执行余弦距离检索。
4. 检索器完成相关度转换、阈值过滤、菜谱去重和 Top-K 截断。
5. 本地没有合适结果时，Agent 调用 Tavily 联网搜索。
6. 最终结果通过 `ChefResponse` 结构化输出，后端校验来源后流式发送给前端。

### 图片请求

1. 前端向后端申请 OSS 预签名上传地址，并将图片直接上传到 OSS。
2. 多模态模型识别图片中可见食材，返回名称、粗略数量和置信等级。
3. 用户在前端确认、删除、修改或补充食材。
4. 用户确认后的食材作为权威清单进入 Agent 和 RAG 流程。

视觉模型的置信等级只用于提示用户复核，不代表食品安全判断。系统不会仅凭图片断言食材新鲜或可食用。

## 技术栈

| 层级 | 技术 |
|---|---|
| 后端 | Python 3.13、FastAPI、Uvicorn、Pydantic |
| Agent | LangChain、LangGraph、Tool Calling、Structured Output |
| 模型 | 通义千问 OpenAI 兼容接口、`qwen3.5-plus` |
| Embedding | `text-embedding-v4`，1024 维 |
| 向量数据库 | Chroma，cosine 距离，本地持久化 |
| 联网检索 | Tavily Search |
| 会话存储 | SQLite、LangGraph `SqliteSaver` |
| 图片存储 | 阿里云 OSS 预签名上传 |
| 前端 | Next.js 16、React 19、TypeScript、Tailwind CSS、Lucide Icons |
| 测试与评测 | pytest、Recall@K、MRR、离线词法基线 |

## 项目结构

```text
ai-chef-rag/
├─ app/
│  ├─ agents/                 # 模型工厂、食材识别和私厨 Agent
│  ├─ api/v1/                 # 聊天、食材识别、OSS 等 FastAPI 路由
│  ├─ models/                 # 请求、响应和结构化菜谱 Schema
│  ├─ rag/                    # 菜谱数据结构、Chroma 建库与检索
│  ├─ storage/                # SQLite 聊天历史
│  ├─ tools/                  # 本地 RAG 与联网搜索工具
│  └─ main.py                 # FastAPI 应用入口
├─ frontend/
│  ├─ app/                    # Next.js 页面与全局样式
│  ├─ components/             # 对话、菜谱、来源和食材确认组件
│  ├─ lib/                    # API 请求与 NDJSON 流解析
│  └─ types/                  # TypeScript 类型
├─ knowledge/
│  ├─ recipes/recipes.jsonl   # 300 道结构化中文菜谱
│  └─ evaluation/             # 100 条检索评测集
├─ reports/                   # 数据质量和检索评测报告
├─ scripts/                   # 数据生成、建库、查询、评测和前端构建脚本
├─ tests/                     # 自动化测试
├─ .env.example              # 后端环境变量模板，不包含真实密钥
├─ langgraph.json            # LangGraph 配置
└─ pyproject.toml            # Python 依赖与项目配置
```

`db/`、`app/static/`、`.venv/`、`node_modules/` 和真实 `.env` 都是本地生成内容，不提交到仓库。

## 知识库与检索设计

### 统一菜谱数据结构

每行 JSONL 表示一份完整菜谱，主要字段包括：

- 菜谱 ID、标题、别名、菜系和分类。
- 烹饪方式、口味、难度、份量和时间。
- 定量食材、预处理方式和是否可选。
- 连续编号的烹饪步骤和步骤耗时。
- 饮食标签、过敏原和安全提示。
- 检索关键词、来源、许可证和审核状态。

Pydantic 和数据生成脚本会检查主键唯一性、标题唯一性、步骤连续性、时间一致性、食材重复和风险食材安全提示等规则。

### 检索策略

当前每道菜作为一个完整 Document。单道菜长度可控，整菜粒度能够避免食材、步骤和安全提示被切分到不同片段。

Chroma 显式使用 cosine 距离。业务层将距离转换为 0 到 1 的相关度：

```text
relevance = clamp(1 - cosine_distance, 0, 1)
```

默认检索参数：

```dotenv
RAG_TOP_K=4
RAG_SCORE_THRESHOLD=0.25
```

检索器会先获取较大的候选集，再执行阈值过滤、按菜谱 ID 去重和 Top-K 截断。

## 检索评测

项目包含 100 条检索评测查询。当前真实 Chroma + `text-embedding-v4` 评测结果如下：

| 指标 | 结果 |
|---|---:|
| Recall@1 | 0.95 |
| Recall@3 | 0.99 |
| Recall@5 | 1.00 |
| MRR | 0.9725 |

报告文件：

- `reports/rag_evaluation_lexical.json`
- `reports/rag_evaluation_vector.json`
- `reports/recipe_dataset_quality.json`

这些查询由数据生成脚本根据当前菜谱字段构造，适合做版本回归和检索策略对比，但不能替代真实用户问题、库外负样本和独立人工标注评测。

## 快速开始

### 1. 环境要求

- Python 3.12 或 3.13
- Node.js 20+
- npm
- 通义千问 DashScope API Key
- Tavily API Key
- 阿里云 OSS Bucket 和访问凭证，只有使用图片上传时需要

### 2. 获取代码

```powershell
git clone <your-repository-url>
cd ai-chef-rag
```

### 3. 创建 Python 环境

Windows PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

macOS 或 Linux：

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
```

### 4. 安装前端依赖

```powershell
cd frontend
npm ci
cd ..
```

### 5. 配置环境变量

复制后端配置模板：

```powershell
Copy-Item .env.example .env
```

macOS 或 Linux：

```bash
cp .env.example .env
```

编辑 `.env`，将所有 `xxxx` 替换为自己的配置：

```dotenv
DASHSCOPE_API_KEY=xxxx
TAVILY_API_KEY=xxxx
OSS_ACCESS_KEY_ID=xxxx
OSS_ACCESS_KEY_SECRET=xxxx
OSS_BUCKET=xxxx
```

完整配置说明：

| 变量 | 必需 | 作用 |
|---|---|---|
| `DASHSCOPE_API_KEY` | 是 | 聊天模型和 Embedding 鉴权 |
| `DASHSCOPE_BASE_URL` | 是 | DashScope OpenAI 兼容接口地址 |
| `DASHSCOPE_CHAT_MODEL` | 是 | Agent 和图片识别使用的聊天模型 |
| `DASHSCOPE_ENABLE_THINKING` | 是 | 当前 Tool Calling 链路建议保持 `false` |
| `DASHSCOPE_EMBEDDING_MODEL` | 是 | 菜谱向量化模型 |
| `DASHSCOPE_EMBEDDING_DIMENSIONS` | 是 | 向量维度，修改后必须重建索引 |
| `RAG_TOP_K` | 否 | 最终返回的本地菜谱数量 |
| `RAG_SCORE_THRESHOLD` | 否 | 本地检索最低相关度 |
| `RAG_RECIPE_DATASET` | 否 | 结构化菜谱数据路径 |
| `TAVILY_API_KEY` | 完整 Agent 需要 | 本地无结果时联网搜索 |
| `OSS_ACCESS_KEY_ID` | 图片功能需要 | OSS 上传鉴权 |
| `OSS_ACCESS_KEY_SECRET` | 图片功能需要 | OSS 上传鉴权 |
| `OSS_ENDPOINT` | 图片功能需要 | OSS Endpoint |
| `OSS_BUCKET` | 图片功能需要 | OSS Bucket 名称 |

当前结构化输出依赖 Function Calling。部分千问模型在 thinking 模式下与强制工具选择不兼容，因此默认使用：

```dotenv
DASHSCOPE_ENABLE_THINKING=false
```

### 6. 构建向量索引

仓库不提交本地 Chroma 数据库。首次运行前需要根据 JSONL 菜谱重建索引：

```powershell
python -m scripts.build_recipe_index
```

预期输出：

```text
Recipe index rebuilt successfully: 300 recipe documents
Persist directory: ...\db\chroma
```

修改 Embedding 模型、向量维度、菜谱内容或检索文本后，都应重新执行该命令。

### 7. 验证本地检索

先绕过 Agent，单独确认 RAG 是否正常：

```powershell
python -m scripts.query_recipe_index "我有西红柿和鸡蛋，想做一道简单家常菜"
```

预期结果应包含“西红柿炒鸡蛋”和对应本地来源。

### 8. 运行测试与评测

自动化测试不调用外部模型，不消耗 API 额度：

```powershell
python -m pytest -q
```

运行不调用外部 API 的词法基线：

```powershell
python -m scripts.evaluate_recipe_retrieval --mode lexical
```

索引构建完成后，运行真实向量检索评测：

```powershell
python -m scripts.evaluate_recipe_retrieval --mode vector
```

### 9. 启动方式一：前后端一体化

先将 Next.js 静态导出并同步到 `app/static/`：

```powershell
python -m scripts.build_frontend
```

启动 FastAPI：

```powershell
python -m app.main
```

浏览器访问：

```text
http://127.0.0.1:8001
```

`app/static/` 是生成目录，不提交到 Git。每次修改前端后需要重新运行 `python -m scripts.build_frontend`。

### 10. 启动方式二：前后端开发模式

终端一，启动 FastAPI：

```powershell
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8001
```

终端二，启动 Next.js：

```powershell
cd frontend
Copy-Item .env.local.example .env.local
npm run dev
```

浏览器访问：

```text
http://localhost:3000
```

## API 接口

启动后可以访问 `http://127.0.0.1:8001/docs` 查看 OpenAPI 文档。

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/api/v1/system/status` | 检查 RAG 是否可用及索引文档数 |
| `POST` | `/api/v1/ingredients/detect` | 根据图片 URL 识别食材 |
| `POST` | `/api/v1/chat/stream` | 运行 Agent 并返回 NDJSON 事件流 |
| `GET` | `/api/v1/chat/threads` | 获取会话列表 |
| `GET` | `/api/v1/chat/messages` | 获取指定会话消息 |
| `DELETE` | `/api/v1/chat/messages` | 清空指定会话 |
| `DELETE` | `/api/v1/chat/threads/{thread_id}` | 删除指定会话 |
| `GET` | `/api/v1/oss/presign` | 申请 OSS 预签名上传 URL |

### NDJSON 事件

`/api/v1/chat/stream` 返回 `application/x-ndjson`，每行是一个完整 JSON 事件：

| 事件 | 作用 |
|---|---|
| `status` | 当前业务阶段，例如本地检索或联网搜索 |
| `sources` | 已确认的本地或网页来源 |
| `result` | 最终 `ChefResponse` 结构化结果 |
| `error` | 用户可读的错误信息 |
| `done` | 本次流结束 |

前端展示的是业务处理阶段，不输出模型内部思考过程。

## 常用维护命令

重新生成菜谱、评测集和质量报告：

```powershell
python -m scripts.generate_recipe_dataset
```

重新构建向量索引：

```powershell
python -m scripts.build_recipe_index
```

单独查询索引：

```powershell
python -m scripts.query_recipe_index "豆腐和菌菇，想做清淡一点"
```

重新构建前端静态资源：

```powershell
python -m scripts.build_frontend
```

## 常见问题

### 提示 `DASHSCOPE_API_KEY is required`

确认项目根目录存在 `.env`，变量名拼写正确，并且命令从项目根目录执行。

### 修改 Embedding 配置后无法查询

不同模型或维度的向量不能混用。删除旧索引并重新执行：

```powershell
python -m scripts.build_recipe_index
```

### 出现 `tool_choice` 与 thinking mode 冲突

将 `.env` 中的配置改为：

```dotenv
DASHSCOPE_ENABLE_THINKING=false
```

### `python -m app.main` 没有显示前端

仓库不包含生成后的 `app/static/`。先安装前端依赖并执行：

```powershell
python -m scripts.build_frontend
```

### 图片上传或识别失败

依次检查 OSS 凭证、Bucket、Endpoint、Bucket 访问策略、图片 URL 是否能被模型访问，以及当前聊天模型是否支持视觉输入。

## 安全说明

- 不要提交 `.env`、`frontend/.env.local`、数据库、日志或本地向量索引。
- `.env.example` 中只保留 `xxxx` 占位符，不应写入任何真实凭证。
- 当前接口未实现用户鉴权和限流，只建议本地开发或受控网络使用。
- 公网部署前需要限制 CORS、保护 OSS 预签名接口、增加认证、HTTPS、速率限制和调用预算。
- SQLite 数据库可能包含用户对话、图片 URL、工具结果和 Agent checkpoint，不应公开上传。
- 如果启用 LangSmith 等链路追踪服务，需要确认提示词和工具结果的数据合规策略。

## 当前边界与后续方向

当前版本已经完成可运行、可引用、可回退和可评测的 RAG Agent 闭环，但仍有以下改进空间：

1. 增加独立人工编写的真实查询和库外负样本，校准检索阈值。
2. 将本地检索与联网兜底改为显式 LangGraph `StateGraph` 条件路由。
3. 引入 BM25 + 向量混合检索、元数据过滤和 reranker。
4. 增加最终回答忠实度、来源正确率和限制条件违反率评测。
5. 对菜谱内容进行独立人工审核和真实试做验证。
6. 增加鉴权、限流、Tracing、容器化和 PostgreSQL 持久化方案。

## 补充文档

更详细的实现说明见：

- [知识库说明](./knowledge/README.md)
- [知识库扩容与检索评测报告](./reports/知识库扩容与检索评测报告.md)
