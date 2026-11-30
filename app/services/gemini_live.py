"""Gemini Live receive loop, including server-side tool/function calling."""

import asyncio
import logging


async def relay_gemini_responses(session, websocket, on_tool_call=None):
    """Forward all Gemini response turns and execute declared function calls.

    The google-genai SDK receive() iterator can end after a completed model
    turn. Re-enter it for subsequent turns. Function calls are executed on the
    server and their results are sent back to Gemini via send_tool_response.
    """
    while True:
        async for message in session.receive():
            tool_call = getattr(message, "tool_call", None)
            function_calls = getattr(tool_call, "function_calls", None) or []
            if function_calls:
                from google.genai import types

                responses = []
                ui_results = []
                for function_call in function_calls:
                    name = str(getattr(function_call, "name", "") or "")
                    call_id = getattr(function_call, "id", None)
                    args = getattr(function_call, "args", None) or {}
                    if not isinstance(args, dict):
                        try:
                            args = dict(args)
                        except Exception:
                            args = {}
                    try:
                        if on_tool_call is None:
                            result = {"ok": False, "message": "This tool is not available."}
                        else:
                            result = await on_tool_call(name, args)
                    except Exception:
                        logging.exception("Gemini voice tool failed: %s", name)
                        result = {"ok": False, "message": "The requested action could not be completed. Please try again."}
                    responses.append(types.FunctionResponse(
                        name=name,
                        id=call_id,
                        response={"result": result},
                    ))
                    ui_results.append({"name": name, "result": result})
                await session.send_tool_response(function_responses=responses)
                for item in ui_results:
                    await websocket.send_json({"type": "tool_result", **item})

            server_content = getattr(message, "server_content", None)
            if not server_content:
                continue

            model_turn = getattr(server_content, "model_turn", None)
            if model_turn:
                for part in (getattr(model_turn, "parts", None) or []):
                    inline_data = getattr(part, "inline_data", None)
                    audio_data = getattr(inline_data, "data", None) if inline_data else None
                    if audio_data:
                        await websocket.send_bytes(bytes(audio_data))

            output_transcription = getattr(server_content, "output_transcription", None)
            spoken_text = str(getattr(output_transcription, "text", "") or "").strip()
            if spoken_text:
                await websocket.send_json({"type": "assistant_transcript", "text": spoken_text})

            if getattr(server_content, "turn_complete", False):
                await websocket.send_json({"type": "turn_complete"})

        # Yield before re-entering receive() for the next completed turn.
        await asyncio.sleep(0)
