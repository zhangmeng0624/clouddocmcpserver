# Create Cloud Document
POST /doc/create
Creates a new cloud document with title and initial content. 
python
运行
## Request params
params = [
    "AI 项目需求文档",  # Document title (required)
    "# 项目概述\n文档初始内容",  # Document initial content (optional, default empty)
    "fold_123456"  # Parent folder ID (optional, default root directory)
]

## Response
[
    "doc_789012",  # Generated document ID (core identifier for AI operations)
    "AI 项目需求文档",  # Document title
    "2025-01-01 12:00:00",  # Creation time
    "https://docs.example.com/doc_789012"  # Document access URL
]
# Update Cloud Document Content
POST /doc/update/content
Updates the full content of an existing cloud document (overwrite mode). 
python
运行
## Request params
params = [
    "doc_789012",  # Document ID (required, core identifier)
    "# 项目概述\n更新后的完整文档内容\n## 功能模块\n新增模块说明"  # New full document content (required)
]

## Response
[
    "doc_789012",  # Document ID
    True,  # Update success status (True/False)
    "2025-01-01 12:10:00",  # Last update time
    "https://docs.example.com/doc_789012"  # Document access URL
]
# Append Content to Cloud Document
POST /mcp/cloud-docs/append
Appends content to the end of an existing cloud document (non-overwrite mode).

## Request params
params = [
    "doc_789012",  # Document ID (required)
    "\n## 补充说明\nAI生成的追加内容"  # Content to append (required)
]

## Response
[
    "doc_789012",  # Document ID
    True,  # Append success status
    "2025-01-01 12:15:00",  # Last update time
    1280  # Total document character count after append
]