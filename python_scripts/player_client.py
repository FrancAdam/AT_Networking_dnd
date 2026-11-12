import asyncio
import sys
import websockets

HOST = sys.argv[1] if len(sys.argv) > 1 else "localhost"


async def receive(ws):
    async for message in ws:
        print("Got:", message)


async def send(ws):
    while True:
        text = await asyncio.to_thread(input, "> ")
        await ws.send(text)


async def main():
    async with websockets.connect(f"ws://{HOST}:8765") as ws:
        await asyncio.gather(receive(ws), send(ws))


asyncio.run(main())