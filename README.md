# CloudDoc MCP Server

基于 Model Context Protocol (MCP) 的云文档管理服务，将传统云文档 API 接口升级为面向 AI 场景优化的工具化能力，让大模型调用更准确、速度更快、效果更好。

## 特性

- **Streamable HTTP 协议** — 支持最新的 MCP Streamable HTTP 传输协议，单一 `/mcp` 端点
- **AI 场景优化** — 语义化工具描述、结构化参数注解、场景化使用指引
- **本地 & 部署** — 可本地启动开发，也可独立部署到云环境（VPS、云函数等）
- **异步架构** — 基于 httpx 异步 HTTP 客户端，高性能非阻塞 IO

## 快速开始

### 环境要求

- Python >= 3.10

### 安装

```bash
# 创建虚拟环境
python -m venv .venv

# 激活虚拟环境 (Windows)
.venv\Scripts\activate

# 激活虚拟环境 (macOS/Linux)
source .venv/bin/activate

# 安装依赖
pip install fastmcp httpx pydantic
```

### 配置

复制 `.env.example` 为 `.env`，修改配置项：

```env
CLOUD_DOC_API_BASE_URL=https://your-cloud-doc-api.example.com
MCP_HOST=0.0.0.0
MCP_PORT=8000
```

### 启动服务

```bash
# 设置 Python 路径
# Windows
set PYTHONPATH=src
# macOS/Linux
export PYTHONPATH=src

# 启动
python -m clouddoc_mcp.server
```

服务启动后，MCP 端点地址为 `http://0.0.0.0:8000/mcp`

### Docker 部署

```bash
docker build -t clouddoc-mcp-server .
docker run -p 8000:8000 -e CLOUD_DOC_API_BASE_URL=https://your-api.example.com clouddoc-mcp-server
```

## MCP 工具列表

| 工具名称 | 说明 | 对应 API |
|---|---|---|
| `create_cloud_doc` | 创建新的云文档 | `POST /doc/create` |
| `update_cloud_doc_content` | 全量覆盖更新文档内容 | `POST /doc/update/content` |
| `append_cloud_doc_content` | 追加内容到文档末尾（不覆盖） | `POST /mcp/cloud-docs/append` |

## 项目结构

```
clouddocmcpserver/
├── docs/
│   └── API_REFERENCE.md       # 后端 API 接口文档
├── src/clouddoc_mcp/
│   ├── __init__.py
│   ├── server.py               # MCP Server 主服务（工具定义）
│   └── service/
│       ├── __init__.py
│       └── api_client.py       # 后端 API 客户端封装
├── .env.example
├── .gitignore
├── pyproject.toml
└── README.md
```

## 环境变量

| 变量名 | 说明 | 默认值 |
|---|---|---|
| `CLOUD_DOC_API_BASE_URL` | 后端云文档 API 基础地址 | (空) |
| `MCP_HOST` | 服务监听地址 | `0.0.0.0` |
| `MCP_PORT` | 服务监听端口 | `8000` |

## License

MIT
