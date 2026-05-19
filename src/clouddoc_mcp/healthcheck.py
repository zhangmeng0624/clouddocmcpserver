import os
import socket
import sys


def _health_host() -> str:
    host = os.getenv("MCP_HEALTH_HOST") or os.getenv("MCP_HOST", "127.0.0.1")
    if host in {"0.0.0.0", "::", ""}:
        return "127.0.0.1"
    return host


def main() -> int:
    host = _health_host()
    port = int(os.getenv("MCP_PORT", "8000"))
    timeout = float(os.getenv("MCP_HEALTH_TIMEOUT", "3"))

    try:
        with socket.create_connection((host, port), timeout=timeout):
            return 0
    except OSError as exc:
        print(f"Healthcheck failed for {host}:{port}: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
