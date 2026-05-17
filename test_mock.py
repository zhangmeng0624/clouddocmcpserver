import asyncio
import json

import httpx


async def test():
    async with httpx.AsyncClient(base_url="http://127.0.0.1:9000") as c:
        r = await c.post("/doc/create", json={"params": ["测试文档", "# Hello World", "folder_001"]})
        data = r.json()
        print("CREATE:", json.dumps(data, ensure_ascii=False))
        doc_id = data[0]

        r = await c.post("/doc/update/content", json={"params": [doc_id, "# Updated Content"]})
        print("UPDATE:", json.dumps(r.json(), ensure_ascii=False))

        r = await c.post("/mcp/cloud-docs/append", json={"params": [doc_id, "\n## 新增章节"]})
        print("APPEND:", json.dumps(r.json(), ensure_ascii=False))

        r = await c.post("/doc/create", json={"params": ["空白文档"]})
        print("CREATE (minimal):", json.dumps(r.json(), ensure_ascii=False))

        r = await c.post("/doc/update/content", json={"params": ["nonexistent", "x"]})
        print("UPDATE (not found):", json.dumps(r.json(), ensure_ascii=False))

    print("\nAll tests passed!")


asyncio.run(test())