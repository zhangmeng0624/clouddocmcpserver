import json
import uuid
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler

MOCK_HOST = "127.0.0.1"
MOCK_PORT = 9000
MOCK_BASE_URL = f"http://{MOCK_HOST}:{MOCK_PORT}"

_doc_store: dict[str, dict] = {}


def _now() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


class MockHandler(BaseHTTPRequestHandler):

    def _send_json(self, data: list, status: int = 200):
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        raw = self.rfile.read(length)
        return json.loads(raw)

    def do_POST(self):
        try:
            body = self._read_body()
            params: list = body.get("params", [])
            path = self.path.rstrip("/")

            if path == "/doc/create":
                self._handle_create(params)
            elif path == "/doc/update/content":
                self._handle_update(params)
            elif path == "/mcp/cloud-docs/append":
                self._handle_append(params)
            else:
                self._send_json(
                    ["error", f"Unknown endpoint: {path}"], status=404
                )
        except Exception as e:
            self._send_json(["error", str(e)], status=500)

    def _handle_create(self, params: list):
        title = params[0] if len(params) > 0 else "Untitled"
        content = params[1] if len(params) > 1 else ""
        folder_id = params[2] if len(params) > 2 else ""

        doc_id = f"doc_{uuid.uuid4().hex[:12]}"
        created_at = _now()
        url = f"{MOCK_BASE_URL}/doc/{doc_id}"

        _doc_store[doc_id] = {
            "title": title,
            "content": content,
            "folder_id": folder_id,
            "created_at": created_at,
            "updated_at": created_at,
        }

        print(f"[MOCK] Created doc: {doc_id} | title={title} | folder={folder_id or '(root)'}")
        self._send_json([doc_id, title, created_at, url])

    def _handle_update(self, params: list):
        doc_id = params[0] if len(params) > 0 else ""
        content = params[1] if len(params) > 1 else ""

        if doc_id not in _doc_store:
            self._send_json([doc_id, False, _now(), ""])
            return

        _doc_store[doc_id]["content"] = content
        _doc_store[doc_id]["updated_at"] = _now()
        url = f"{MOCK_BASE_URL}/doc/{doc_id}"

        print(f"[MOCK] Updated doc: {doc_id} | chars={len(content)}")
        self._send_json([doc_id, True, _doc_store[doc_id]["updated_at"], url])

    def _handle_append(self, params: list):
        doc_id = params[0] if len(params) > 0 else ""
        content = params[1] if len(params) > 1 else ""

        if doc_id not in _doc_store:
            self._send_json([doc_id, False, _now(), 0])
            return

        _doc_store[doc_id]["content"] += content
        _doc_store[doc_id]["updated_at"] = _now()
        total_chars = len(_doc_store[doc_id]["content"])

        print(f"[MOCK] Appended to doc: {doc_id} | +{len(content)} chars | total={total_chars}")
        self._send_json([doc_id, True, _doc_store[doc_id]["updated_at"], total_chars])

    def log_message(self, format, *args):
        print(f"[MOCK] {args[0]}")


if __name__ == "__main__":
    server = HTTPServer((MOCK_HOST, MOCK_PORT), MockHandler)
    print(f"Mock API server running at {MOCK_BASE_URL}")
    print(f"Endpoints:")
    print(f"  POST /doc/create")
    print(f"  POST /doc/update/content")
    print(f"  POST /mcp/cloud-docs/append")
    print()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nMock server stopped.")
        server.shutdown()