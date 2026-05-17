import os
from typing import Annotated

from dotenv import load_dotenv
from fastmcp import FastMCP
from pydantic import Field

from clouddoc_mcp.service.api_client import CloudDocClient

load_dotenv()

mcp = FastMCP(
    "CloudDoc MCP Server",
    instructions=(
        "You are a cloud document management assistant. "
        "You can create, update, and append content to cloud documents. "
        "When the user asks you to write or edit a document, use the appropriate tool. "
        "For new documents, use create_cloud_doc. "
        "To replace all content in an existing document, use update_cloud_doc_content. "
        "To add content to the end of an existing document without overwriting, use append_cloud_doc_content. "
        "Always confirm the document ID with the user before updating or appending."
    ),
)

_api_client: CloudDocClient | None = None


def _get_api_client() -> CloudDocClient:
    global _api_client
    if _api_client is None:
        _api_client = CloudDocClient()
    return _api_client


@mcp.tool()
async def create_cloud_doc(
    title: Annotated[
        str,
        Field(
            description="Document title. Should be concise and descriptive, e.g. 'AI Project Requirements', 'Meeting Notes 2025-01-15'."
        ),
    ],
    content: Annotated[
        str,
        Field(
            description="Initial document content in Markdown format. Supports headings, lists, code blocks, tables, etc. Leave empty to create a blank document."
        ),
    ] = "",
    folder_id: Annotated[
        str,
        Field(
            description="Parent folder ID to place the document in. Leave empty to create in the root directory."
        ),
    ] = "",
) -> str:
    """Create a new cloud document with a title and optional initial content.

    Use this tool when you need to create a brand new document. The document will be
    created in the cloud and you will receive a unique document ID for future operations.

    Best practices:
    - Provide a clear, descriptive title that reflects the document's purpose
    - Use Markdown formatting for structured content (headings, lists, code blocks)
    - You can create a blank document and add content later via append
    """
    client = _get_api_client()
    try:
        result = await client.create_doc(title=title, content=content, folder_id=folder_id)
        return (
            f"Document created successfully!\n"
            f"- Document ID: {result.doc_id}\n"
            f"- Title: {result.title}\n"
            f"- Created at: {result.created_at}\n"
            f"- URL: {result.url}\n"
            f"Use the Document ID ({result.doc_id}) to update or append content later."
        )
    except Exception as e:
        return f"Failed to create document: {e}"


@mcp.tool()
async def update_cloud_doc_content(
    doc_id: Annotated[
        str,
        Field(
            description="The unique document ID obtained when the document was created. This is the core identifier for all document operations."
        ),
    ],
    content: Annotated[
        str,
        Field(
            description="The new full document content in Markdown format. This will COMPLETELY REPLACE all existing content. Make sure to include everything you want in the document."
        ),
    ],
) -> str:
    """Overwrite the entire content of an existing cloud document.

    WARNING: This is a full overwrite operation. All previous content will be replaced.
    If you only want to add new content while preserving existing content, use append_cloud_doc_content instead.

    Use this tool when:
    - You need to rewrite the entire document
    - You are correcting or restructuring the full document
    - You want to replace the document with a completely new version
    """
    client = _get_api_client()
    try:
        result = await client.update_doc_content(doc_id=doc_id, content=content)
        if result.success:
            return (
                f"Document content updated successfully!\n"
                f"- Document ID: {result.doc_id}\n"
                f"- Updated at: {result.updated_at}\n"
                f"- URL: {result.url}\n"
                f"The entire document has been replaced with the new content."
            )
        else:
            return f"Document update failed for document ID: {doc_id}. The server reported failure."
    except Exception as e:
        return f"Failed to update document content: {e}"


@mcp.tool()
async def append_cloud_doc_content(
    doc_id: Annotated[
        str,
        Field(
            description="The unique document ID of the target document. The content will be appended to the end of this document."
        ),
    ],
    content: Annotated[
        str,
        Field(
            description="Content to append to the end of the document in Markdown format. Existing content is preserved. Consider adding a newline (\\n) at the beginning for proper formatting separation."
        ),
    ],
) -> str:
    """Append content to the end of an existing cloud document without overwriting.

    This tool adds new content to the end of the document while preserving all existing content.
    It is the safe way to extend a document — no data will be lost.

    Use this tool when:
    - Adding a new section or paragraph to an existing document
    - Supplementing the document with additional information
    - Logging or recording incremental updates
    - You want to preserve all existing content and only add more

    Tip: Start the appended content with a newline character (\\n) or a Markdown heading
    to ensure proper visual separation from the existing content.
    """
    client = _get_api_client()
    try:
        result = await client.append_doc_content(doc_id=doc_id, content=content)
        if result.success:
            return (
                f"Content appended successfully!\n"
                f"- Document ID: {result.doc_id}\n"
                f"- Updated at: {result.updated_at}\n"
                f"- Total character count: {result.total_char_count}\n"
                f"The new content has been added to the end of the document. All previous content is preserved."
            )
        else:
            return f"Content append failed for document ID: {doc_id}. The server reported failure."
    except Exception as e:
        return f"Failed to append content: {e}"


def main():
    host = os.getenv("MCP_HOST", "0.0.0.0")
    port = int(os.getenv("MCP_PORT", "8000"))
    mcp.run(transport="streamable-http", host=host, port=port)


if __name__ == "__main__":
    main()
