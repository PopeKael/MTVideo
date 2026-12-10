"""Record ComfyUI execution-stage and sampler-progress websocket events."""

import argparse
import asyncio
import json
from datetime import datetime, timezone
from pathlib import Path

import aiohttp


async def record(url: str, output: Path, timeout_seconds: int) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    deadline = asyncio.get_running_loop().time() + timeout_seconds
    timeout = aiohttp.ClientTimeout(total=None, connect=10, sock_connect=10, sock_read=None)
    async with aiohttp.ClientSession(timeout=timeout) as session:
        async with session.ws_connect(url, heartbeat=30) as ws:
            with output.open("a", encoding="utf-8") as stream:
                def write(event: dict) -> None:
                    event["observed_utc"] = datetime.now(timezone.utc).isoformat()
                    stream.write(json.dumps(event, separators=(",", ":")) + "\n")
                    stream.flush()

                write({"type": "monitor_connected"})
                while asyncio.get_running_loop().time() < deadline:
                    try:
                        message = await ws.receive(timeout=max(1, deadline - asyncio.get_running_loop().time()))
                    except asyncio.TimeoutError:
                        break
                    if message.type == aiohttp.WSMsgType.TEXT:
                        try:
                            event = json.loads(message.data)
                        except json.JSONDecodeError:
                            continue
                        if event.get("type") in {
                            "status", "execution_start", "execution_cached", "executing",
                            "executed", "progress", "execution_error",
                        }:
                            write(event)
                            payload = event.get("data") or {}
                            if event.get("type") == "execution_error":
                                break
                            if event.get("type") == "executing" and payload.get("node") is None:
                                break
                    elif message.type in {aiohttp.WSMsgType.CLOSED, aiohttp.WSMsgType.ERROR}:
                        break


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--timeout-seconds", type=int, default=2700)
    args = parser.parse_args()
    asyncio.run(record(args.url, args.output, args.timeout_seconds))


if __name__ == "__main__":
    main()
