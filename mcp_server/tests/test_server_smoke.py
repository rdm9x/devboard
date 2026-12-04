"""Smoke: MCP-сервер импортируется и регистрирует все инструменты.

Ловит несовместимость с SDK `mcp` (в 2.x FastMCP переименован — см. пин `mcp<2`).
"""

from __future__ import annotations

import asyncio


def test_server_registers_tools() -> None:
    from devboard_tasks import server

    tools = asyncio.run(server.mcp.list_tools())
    names = {t.name for t in tools}
    assert len(names) == 33
    assert {"create_task", "list_tasks", "submit_result", "register_task_artifact"} <= names
