import asyncio
from types import SimpleNamespace

import pytest


class FakeWebSocket:
    def __init__(self):
        self.events = []

    async def send_bytes(self, data):
        self.events.append(("bytes", data))

    async def send_json(self, data):
        self.events.append(("json", data))


class FakeLiveSession:
    def __init__(self):
        self.receive_calls = 0

    async def receive(self):
        self.receive_calls += 1
        if self.receive_calls <= 2:
            content = SimpleNamespace(
                model_turn=None,
                output_transcription=SimpleNamespace(text=f"reply {self.receive_calls}"),
                turn_complete=True,
            )
            yield SimpleNamespace(server_content=content)
        else:
            # Keep the third receive() pending until the test cancels the task.
            await asyncio.Future()


@pytest.mark.asyncio
async def test_gemini_receiver_reenters_receive_after_each_turn():
    from app.services.gemini_live import relay_gemini_responses

    session = FakeLiveSession()
    websocket = FakeWebSocket()
    task = asyncio.create_task(relay_gemini_responses(session, websocket))
    try:
        for _ in range(50):
            completed = [event for kind, event in websocket.events if kind == "json" and event.get("type") == "turn_complete"]
            if len(completed) >= 2:
                break
            await asyncio.sleep(0.001)
        assert len([event for kind, event in websocket.events if kind == "json" and event.get("type") == "turn_complete"]) == 2
        transcripts = [event["text"] for kind, event in websocket.events if kind == "json" and event.get("type") == "assistant_transcript"]
        assert transcripts == ["reply 1", "reply 2"]
        assert session.receive_calls >= 3
    finally:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task


@pytest.mark.asyncio
async def test_gemini_receiver_executes_tool_call_and_sends_function_response(monkeypatch):
    import sys
    import types as pytypes
    from app.services.gemini_live import relay_gemini_responses

    fake_google = pytypes.ModuleType("google")
    fake_genai = pytypes.ModuleType("google.genai")

    class FunctionResponse:
        def __init__(self, **kwargs):
            self.kwargs = kwargs

    fake_genai.types = pytypes.SimpleNamespace(FunctionResponse=FunctionResponse)
    fake_google.genai = fake_genai
    monkeypatch.setitem(sys.modules, "google", fake_google)
    monkeypatch.setitem(sys.modules, "google.genai", fake_genai)

    class ToolSession:
        def __init__(self):
            self.response = None
            self.calls = 0

        async def receive(self):
            self.calls += 1
            if self.calls == 1:
                yield SimpleNamespace(
                    tool_call=SimpleNamespace(function_calls=[SimpleNamespace(name="list_health_records", id="tool-1", args={})]),
                    server_content=None,
                )
                yield SimpleNamespace(
                    tool_call=None,
                    server_content=SimpleNamespace(model_turn=None, output_transcription=SimpleNamespace(text="I found one record."), turn_complete=True),
                )
            else:
                await asyncio.Future()

        async def send_tool_response(self, *, function_responses):
            self.response = function_responses

    session = ToolSession()
    websocket = FakeWebSocket()

    async def on_tool_call(name, args):
        assert name == "list_health_records" and args == {}
        return {"ok": True, "count": 1}

    task = asyncio.create_task(relay_gemini_responses(session, websocket, on_tool_call=on_tool_call))
    try:
        for _ in range(50):
            if any(kind == "json" and event.get("type") == "turn_complete" for kind, event in websocket.events):
                break
            await asyncio.sleep(0.001)
        assert session.response[0].kwargs["id"] == "tool-1"
        assert session.response[0].kwargs["response"] == {"result": {"ok": True, "count": 1}}
        assert any(kind == "json" and event.get("type") == "tool_result" for kind, event in websocket.events)
        assert any(kind == "json" and event.get("type") == "assistant_transcript" for kind, event in websocket.events)
    finally:
        task.cancel()
        with pytest.raises(asyncio.CancelledError):
            await task
