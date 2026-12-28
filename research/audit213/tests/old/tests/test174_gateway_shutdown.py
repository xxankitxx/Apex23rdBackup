"""Check gateway task ownership without starting a server or opening sockets."""
import ast
from pathlib import Path
from types import SimpleNamespace

import pytest


class Cancelled(BaseException):
    pass


@pytest.mark.parametrize("mode", ["disconnect", "send_error", "cancel", "partial_start", "wait_error"])
def test_gateway_request_joins_its_children(mode):
    source = Path(__file__).resolve().parents[1] / "apex" / "gateway.py"
    module = ast.parse(source.read_text(encoding="utf-8-sig"))
    module.body = [n for n in module.body if isinstance(n, ast.AsyncFunctionDef) and n.name == "serve"]
    connections = {"ticks": 0}
    tasks, joined, logs = [], [], []

    class Task:
        def __init__(self, coro):
            if tasks and mode == "partial_start":
                raise ValueError("setup")
            coro.close()
            self.finished = self.cancelled = False
            tasks.append(self)

        def done(self):
            return self.finished or self.cancelled

        def cancel(self):
            assert not self.finished
            self.cancelled = True

        def exception(self):
            return ValueError("send") if mode == "send_error" else None

    async def wait(group, return_when):
        assert group == set(tasks) and return_when == "first"
        if mode == "cancel":
            raise Cancelled()
        if mode == "wait_error":
            raise ValueError("wait")
        winner = tasks[0 if mode == "send_error" else 1]
        winner.finished = True
        return {winner}, group - {winner}

    async def gather(*group, return_exceptions):
        assert return_exceptions and connections["ticks"] == 1
        assert all(task.done() for task in group)
        joined.extend(group)

    async def noop(*_):
        pass

    api = SimpleNamespace(ensure_future=Task, FIRST_COMPLETED="first", wait=wait, gather=gather)
    ns = dict(asyncio=api, CONN=connections, MAX_CONN=2, _until_closed=noop, WebSocket=object,
              origin_ok=lambda _: True, attach=lambda: None, WebSocketDisconnect=ConnectionError,
              _log=lambda key, msg: logs.append((key, msg)))
    exec(compile(module, str(source), "exec"), ns)
    request = ns["serve"](SimpleNamespace(accept=noop), "ticks", noop)
    with pytest.raises(Cancelled if mode == "cancel" else StopIteration):
        request.send(None)
    assert connections["ticks"] == 0
    assert set(joined) == set(tasks)
    assert len(joined) == (1 if mode == "partial_start" else 2)
    assert sum(task.cancelled for task in tasks) == (2 if mode in ("cancel", "wait_error") else 1)
    assert len(logs) == int(mode in ("send_error", "partial_start", "wait_error"))
