# CloudDoc MCP Server - 项目完整信息

## 1. 项目概述

CloudDoc MCP Server 是一个基于 Model Context Protocol (MCP) 的云文档管理服务。它在原有云文档 API 接口基础上进行了面向 AI 场景的封装与优化，将传统接口调用升级为更适合大模型理解和执行的"工具化能力"。

**核心价值**：让大模型调用更准确、速度更快、效果更好。

### 技术栈

| 组件 | 技术 | 版本 |
|---|---|---|
| MCP 框架 | FastMCP | >= 2.4.0 (当前 3.3.1) |
| HTTP 客户端 | httpx | >= 0.27.0 |
| 数据校验 | Pydantic | >= 2.0.0 |
| 传输协议 | Streamable HTTP | MCP 协议版本 2025-03-26 |
| ASGI 服务器 | Uvicorn | (FastMCP 内置) |

---

## 2. 项目结构

```
clouddocmcpserver/
├── docs/
│   └── API_REFERENCE.md           # 后端 API 接口参考文档
├── src/
│   └── clouddoc_mcp/
│       ├── __init__.py             # 包入口，导出 CloudDocClient
│       ├── server.py               # MCP Server 主服务（工具定义与注册）
│       └── service/
│           ├── __init__.py
│           └── api_client.py       # 后端 API 客户端封装（CloudDocClient）
├── .env                            # 环境变量配置（本地开发）
├── .env.example                    # 环境变量模板
├── .gitignore
├── pyproject.toml                  # 项目依赖与构建配置
├── README.md                       # 项目基本信息
└── agent.md                        # 本文件 - 项目完整信息
```

---

## 3. 模块详细说明

### 3.1 `service/api_client.py` — 后端 API 客户端

封装了与后端云文档 API 的所有 HTTP 通信逻辑。

**类：`CloudDocClient`**

| 方法 | 参数 | 返回类型 | 说明 |
|---|---|---|---|
| `__init__` | `base_url: str \| None`, `timeout: float = 30.0` | — | 初始化客户端，base_url 优先取参数，其次取环境变量 `CLOUD_DOC_API_BASE_URL` |
| `create_doc` | `title: str`, `content: str = ""`, `folder_id: str = ""` | `CreateDocResponse` | 创建云文档 |
| `update_doc_content` | `doc_id: str`, `content: str` | `UpdateDocResponse` | 全量覆盖更新文档内容 |
| `append_doc_content` | `doc_id: str`, `content: str` | `AppendDocResponse` | 追加内容到文档末尾 |
| `close` | — | `None` | 关闭 HTTP 连接 |

**响应模型：**

| 模型 | 字段 |
|---|---|
| `CreateDocResponse` | `doc_id`, `title`, `created_at`, `url` |
| `UpdateDocResponse` | `doc_id`, `success`, `updated_at`, `url` |
| `AppendDocResponse` | `doc_id`, `success`, `updated_at`, `total_char_count` |

**内部机制：**
- 使用 `httpx.AsyncClient` 实现异步 HTTP 请求
- 连接池复用：`_http_client` 单例模式，避免重复创建连接
- 统一 POST 方法：`_post(path, params)` 发送 JSON 格式请求体 `{"params": [...]}`
- 自动响应解析：将后端返回的数组格式响应映射为 Pydantic 模型

### 3.2 `server.py` — MCP Server 主服务

基于 FastMCP 框架定义 MCP 工具，是整个服务的核心入口。

**Server 配置：**
- 名称：`CloudDoc MCP Server`
- 传输协议：`streamable-http`
- 默认端点：`http://0.0.0.0:8000/mcp`
- Server Instructions：引导 LLM 正确选择工具的全局指令

**注册的 MCP 工具：**

#### `create_cloud_doc`
- **功能**：创建新的云文档
- **参数**：
  - `title` (str, 必填) — 文档标题，应简洁明了
  - `content` (str, 可选, 默认 "") — 初始内容，Markdown 格式
  - `folder_id` (str, 可选, 默认 "") — 父文件夹 ID，空则放根目录
- **AI 优化**：提供最佳实践指引（标题命名建议、Markdown 格式提示、可先创建后追加）
- **对应 API**：`POST /doc/create`

#### `update_cloud_doc_content`
- **功能**：全量覆盖更新文档内容
- **参数**：
  - `doc_id` (str, 必填) — 文档唯一标识
  - `content` (str, 必填) — 新的完整内容，Markdown 格式
- **AI 优化**：明确标注 WARNING 全量覆盖语义，引导 LLM 在仅需追加时选择 `append_cloud_doc_content`
- **对应 API**：`POST /doc/update/content`

#### `append_cloud_doc_content`
- **功能**：追加内容到文档末尾（不覆盖已有内容）
- **参数**：
  - `doc_id` (str, 必填) — 目标文档 ID
  - `content` (str, 必填) — 追加内容，Markdown 格式
- **AI 优化**：强调"安全追加"语义，提供格式分隔提示（建议以换行或标题开头）
- **对应 API**：`POST /mcp/cloud-docs/append`

**客户端管理：**
- `_api_client` 全局单例，懒加载初始化
- `_get_api_client()` 获取或创建客户端实例

**启动入口：**
- `main()` 函数：从环境变量读取 `MCP_HOST` 和 `MCP_PORT`，调用 `mcp.run(transport="streamable-http")`
- `__main__` 支持：可通过 `python -m clouddoc_mcp.server` 直接运行

---

## 4. 后端 API 接口映射

| MCP Tool | HTTP Method | API Path | 请求格式 | 响应格式 |
|---|---|---|---|---|
| `create_cloud_doc` | POST | `/doc/create` | `{"params": [title, content?, folder_id?]}` | `[doc_id, title, created_at, url]` |
| `update_cloud_doc_content` | POST | `/doc/update/content` | `{"params": [doc_id, content]}` | `[doc_id, success, updated_at, url]` |
| `append_cloud_doc_content` | POST | `/mcp/cloud-docs/append` | `{"params": [doc_id, content]}` | `[doc_id, success, updated_at, total_char_count]` |

详细接口文档参见 [docs/API_REFERENCE.md](docs/API_REFERENCE.md)

---

## 5. AI 场景优化策略

本项目对传统 API 接口进行了以下面向 AI 的优化：

### 5.1 语义化工具描述
每个工具都有详细的 docstring，包含：
- 功能说明
- 使用场景（何时用、何时不用）
- 最佳实践
- 注意事项和警告

### 5.2 结构化参数注解
使用 `Annotated[str, Field(description=...)]` 为每个参数提供：
- 精确的语义描述
- 格式要求（如 Markdown）
- 默认值说明
- 使用示例

### 5.3 场景化工具区分
- `update` vs `append` 语义明确区分，避免 LLM 误用覆盖操作
- WARNING 标注高风险操作
- 引导 LLM 在安全场景下选择追加而非覆盖

### 5.4 结构化响应输出
返回格式化的文本结果，包含：
- 操作状态（成功/失败）
- 关键标识信息（文档 ID、URL）
- 时间戳
- 后续操作提示

### 5.5 Server Instructions
全局指令引导 LLM：
- 根据用户意图选择正确工具
- 操作前确认文档 ID
- 区分创建/更新/追加场景

---

## 6. 环境变量

| 变量名 | 说明 | 默认值 | 必填 |
|---|---|---|---|
| `CLOUD_DOC_API_BASE_URL` | 后端云文档 API 基础地址 | `""` | 是 |
| `MCP_HOST` | MCP 服务监听地址 | `0.0.0.0` | 否 |
| `MCP_PORT` | MCP 服务监听端口 | `8000` | 否 |

---

## 7. 部署方式

### 7.1 本地开发

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # macOS/Linux
pip install fastmcp httpx pydantic

set PYTHONPATH=src              # Windows
export PYTHONPATH=src           # macOS/Linux

python -m clouddoc_mcp.server
```

### 7.2 生产部署

```bash
# 使用 pip 安装
pip install -e .

# 直接运行
clouddoc-mcp-server

# 或指定环境变量
CLOUD_DOC_API_BASE_URL=https://api.example.com MCP_PORT=9000 clouddoc-mcp-server
```

### 7.3 Docker 部署

```bash
docker build -t clouddoc-mcp-server .
docker run -p 8000:8000 \
  -e CLOUD_DOC_API_BASE_URL=https://api.example.com \
  clouddoc-mcp-server
```

---

## 8. MCP 客户端连接

支持 Streamable HTTP 的 MCP 客户端可通过以下方式连接：

**端点地址**：`http://<host>:<port>/mcp`

**初始化请求示例**：

```json
POST /mcp
Content-Type: application/json
Accept: application/json, text/event-stream

{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-03-26",
    "capabilities": {},
    "clientInfo": {"name": "my-client", "version": "1.0"}
  }
}
```

**兼容性**：
- 支持 MCP 协议版本 `2025-03-26`（Streamable HTTP）
- 同时兼容 SSE 传输（向后兼容）
