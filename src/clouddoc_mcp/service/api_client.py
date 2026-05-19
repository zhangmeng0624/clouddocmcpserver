import os
from typing import Any

import httpx
from pydantic import BaseModel, Field


class CreateDocResponse(BaseModel):
    doc_id: str = Field(description="Generated document ID")
    title: str = Field(description="Document title")
    created_at: str = Field(description="Creation time")
    url: str = Field(description="Document access URL")


class UpdateDocResponse(BaseModel):
    doc_id: str = Field(description="Document ID")
    success: bool = Field(description="Update success status")
    updated_at: str = Field(description="Last update time")
    url: str = Field(description="Document access URL")


class AppendDocResponse(BaseModel):
    doc_id: str = Field(description="Document ID")
    success: bool = Field(description="Append success status")
    updated_at: str = Field(description="Last update time")
    total_char_count: int = Field(description="Total document character count after append")


class CloudDocClient:
    def __init__(self, base_url: str | None = None, timeout: float = 30.0):
        self.base_url = (base_url or os.getenv("CLOUD_DOC_API_BASE_URL", "")).rstrip("/")
        self.timeout = float(os.getenv("CLOUD_DOC_API_TIMEOUT", str(timeout)))
        self._http_client: httpx.AsyncClient | None = None

    async def _get_http_client(self) -> httpx.AsyncClient:
        if self._http_client is None or self._http_client.is_closed:
            self._http_client = httpx.AsyncClient(
                base_url=self.base_url,
                timeout=self.timeout,
                headers={"Content-Type": "application/json"},
            )
        return self._http_client

    async def close(self):
        if self._http_client and not self._http_client.is_closed:
            await self._http_client.aclose()
            self._http_client = None

    async def _post(self, path: str, params: list[Any]) -> list[Any]:
        client = await self._get_http_client()
        response = await client.post(path, json={"params": params})
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, list):
            raise ValueError(
                f"Unexpected API response format for {path}: expected list, got {type(data).__name__}"
            )
        return data

    async def create_doc(
        self, title: str, content: str = "", folder_id: str = ""
    ) -> CreateDocResponse:
        params: list[Any] = [title]
        if content:
            params.append(content)
        else:
            params.append("")
        if folder_id:
            params.append(folder_id)

        result = await self._post("/doc/create", params)
        return CreateDocResponse(
            doc_id=result[0],
            title=result[1],
            created_at=result[2],
            url=result[3],
        )

    async def update_doc_content(self, doc_id: str, content: str) -> UpdateDocResponse:
        result = await self._post("/doc/update/content", [doc_id, content])
        return UpdateDocResponse(
            doc_id=result[0],
            success=result[1],
            updated_at=result[2],
            url=result[3],
        )

    async def append_doc_content(self, doc_id: str, content: str) -> AppendDocResponse:
        result = await self._post("/mcp/cloud-docs/append", [doc_id, content])
        return AppendDocResponse(
            doc_id=result[0],
            success=result[1],
            updated_at=result[2],
            total_char_count=result[3],
        )
