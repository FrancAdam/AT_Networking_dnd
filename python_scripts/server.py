import asyncio
import websockets

clients = set()


async def handler(ws):
    clients.add(ws)
    print("Client connected")
    try:
        async for message in ws:
            print("Received:", message)
            # send to everyone else
            for other in clients:
                if other != ws: # make sure the sender don't receive their own message
                    await other.send(message)
    finally:
        clients.remove(ws)
        print("Client disconnected")


async def main():
    async with websockets.serve(handler, "0.0.0.0", 8765):
        print("Server running on ws://0.0.0.0:8765")
        await asyncio.Future()


asyncio.run(main())