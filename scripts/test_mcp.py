"""kasugai_qgis MCP サーバーの実プロセス疎通テスト。

使い方:
    cargo build
    python scripts/test_mcp.py

QGIS は起動せず、ヘッドレス API サーバーだけを一時ポートで立てて
MCP initialize/tools/list/tools/call/rest_request を検証する。
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXE = ROOT / "target" / "debug" / "qgis_launcher.exe"
PORT = int(os.environ.get("KASUGAI_QGIS_TEST_PORT", "18500"))
BASE = f"http://127.0.0.1:{PORT}"


def request(path: str, payload: dict | None = None, timeout: float = 10.0):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        BASE + path,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST" if payload is not None else "GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as res:  # nosec B310 - loopback test URL only
        body = res.read().decode("utf-8")
        return res.status, body


def wait_health(timeout: float = 15.0) -> None:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            status, body = request("/health", timeout=1.0)
            if status == 200 and json.loads(body).get("name") == "kasugai_qgis":
                return
        except (OSError, urllib.error.URLError):
            pass
        time.sleep(0.25)
    raise RuntimeError("health check timed out")


def rpc(method: str, params: dict | None = None, rpc_id: int = 1):
    payload = {"jsonrpc": "2.0", "id": rpc_id, "method": method}
    if params is not None:
        payload["params"] = params
    status, body = request("/mcp", payload)
    assert status == 200, (method, status, body)
    data = json.loads(body)
    assert "error" not in data, data
    return data["result"]


def main() -> int:
    if not EXE.exists():
        print(f"debug exe がありません: {EXE}。先に cargo build を実行してください", file=sys.stderr)
        return 2

    proc = subprocess.Popen(  # nosec B603 - fixed local test executable
        [str(EXE), "ai-control-test", "--port", str(PORT), "--no-update-check"],
        cwd=str(ROOT),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        wait_health()

        init = rpc("initialize", rpc_id=1)
        assert init["serverInfo"]["name"] == "kasugai_qgis", init

        tools = rpc("tools/list", rpc_id=2)["tools"]
        names = {tool["name"] for tool in tools}
        expected = {
            "qgis_server_info",
            "qgis_get_settings",
            "qgis_list_profiles",
            "qgis_list_projects",
            "qgis_launch_qgis",
            "qgis_list_processes",
            "qgis_rest_request",
        }
        assert expected <= names, sorted(expected - names)
        # 公開名は全て qgis_<操作> 規約
        assert all(n.startswith("qgis_") for n in names), sorted(names)

        info = rpc("tools/call", {"name": "qgis_server_info", "arguments": {}}, rpc_id=3)
        assert not info.get("isError"), info
        info_text = info["content"][0]["text"]
        assert "kasugai_qgis" in info_text and "/mcp" in info_text, info_text

        # 旧名（接頭辞なし）での呼び出しも受理される（段階的移行）
        legacy = rpc("tools/call", {"name": "server_info", "arguments": {}}, rpc_id=5)
        assert not legacy.get("isError"), legacy

        health = rpc(
            "tools/call",
            {"name": "qgis_rest_request", "arguments": {"method": "GET", "path": "/health"}},
            rpc_id=4,
        )
        assert not health.get("isError"), health
        health_body = json.loads(health["content"][0]["text"])
        assert health_body["status"] == 200, health_body
        assert health_body["body"]["name"] == "kasugai_qgis", health_body

        print(f"OK: MCP 実サーバー疎通テスト成功 ({BASE}/mcp, tools={len(tools)})")
        return 0
    finally:
        try:
            request("/api/v1/server/stop", {}, timeout=2.0)
        except Exception:
            pass
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()
            proc.wait(timeout=5)


if __name__ == "__main__":
    raise SystemExit(main())
