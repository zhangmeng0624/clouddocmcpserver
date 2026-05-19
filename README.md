# CloudDoc MCP Server

CloudDoc MCP Server 是一个基于 Model Context Protocol (MCP) 的云文档管理服务。它把已有云文档 API 封装为适合大模型调用的 MCP 工具，支持创建文档、全量更新文档内容、追加文档内容。

## 功能

- Streamable HTTP：对外提供单一 `/mcp` 端点。
- 云文档工具化：提供 `create_cloud_doc`、`update_cloud_doc_content`、`append_cloud_doc_content` 三个 MCP 工具。
- 独立部署：支持 Python 虚拟环境部署、Docker 镜像部署、Docker Compose 部署。
- 健康检查：容器内置 TCP 健康检查脚本，适合生产环境探活。

## 环境变量

| 变量名 | 说明 | 默认值 | 必填 |
|---|---|---|---|
| `CLOUD_DOC_API_BASE_URL` | 后端云文档 API 基础地址，例如 `https://api.example.com` | 无 | 是 |
| `MCP_HOST` | MCP 服务监听地址 | `0.0.0.0` | 否 |
| `MCP_PORT` | MCP 服务监听端口 | `8000` | 否 |
| `CLOUD_DOC_API_TIMEOUT` | 调用后端 API 的超时时间，单位秒 | `30` | 否 |

服务启动时会校验 `CLOUD_DOC_API_BASE_URL` 和 `MCP_PORT`。关键配置缺失时会直接失败，避免线上服务启动后不可用。

## 本机独立部署

Linux/macOS:

```bash
cp .env.example .env
# 修改 .env 中的 CLOUD_DOC_API_BASE_URL
bash scripts/deploy.sh
bash scripts/start.sh
```

Windows PowerShell:

```powershell
Copy-Item .env.example .env
# 修改 .env 中的 CLOUD_DOC_API_BASE_URL
.\scripts\deploy.ps1
.\scripts\start.ps1
```

启动后 MCP 端点为：

```text
http://<host>:<port>/mcp
```

默认本机访问地址：

```text
http://127.0.0.1:8000/mcp
```

## Docker 部署

直接运行镜像：

```bash
docker build -t clouddoc-mcp-server .
docker run -d \
  --name clouddoc-mcp-server \
  -p 8000:8000 \
  -e CLOUD_DOC_API_BASE_URL=https://your-cloud-doc-api.example.com \
  clouddoc-mcp-server
```

使用 Docker Compose：

```bash
cp .env.example .env
# 修改 .env 中的 CLOUD_DOC_API_BASE_URL
docker compose up -d --build
```

查看日志：

```bash
docker compose logs -f clouddoc-mcp-server
```

停止服务：

```bash
docker compose down
```

## MCP 工具

| 工具名 | 说明 | 后端 API |
|---|---|---|
| `create_cloud_doc` | 创建新的云文档 | `POST /doc/create` |
| `update_cloud_doc_content` | 全量覆盖更新文档内容 | `POST /doc/update/content` |
| `append_cloud_doc_content` | 追加内容到文档末尾，不覆盖已有内容 | `POST /mcp/cloud-docs/append` |

## 开发运行

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -e ".[dev]"
python -m clouddoc_mcp.server
```

Windows PowerShell 下如果直接用源码方式运行，可以先设置：

```powershell
$env:PYTHONPATH = "src"
python -m clouddoc_mcp.server
```

## Mock API

仓库提供了一个本地 mock 后端，便于验证云文档 API 调用：

```bash
python mock_server.py
```

另开终端把 `.env` 配置为：

```env
CLOUD_DOC_API_BASE_URL=http://127.0.0.1:9000
MCP_HOST=0.0.0.0
MCP_PORT=8000
CLOUD_DOC_API_TIMEOUT=30
```

然后启动 MCP 服务即可连接 mock 后端。
