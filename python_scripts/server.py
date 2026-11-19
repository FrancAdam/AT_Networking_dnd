import asyncio
import websockets
import os
import sys

currentdir = os.path.dirname(os.path.abspath(__file__))
parentdir = os.path.dirname(currentdir)
sys.path.insert(0, currentdir)

from yaml_utils import load_conf

clients = set()

async def handler(ws):
    clients.add(ws)
    print(f"Client connected, initiating login:")
    
    user = await login_handler(ws)

    try:
        async for message in ws:
            print(f"{user}: {message}")
            # send to everyone else
            for other in clients:
                if other != ws: # make sure the sender don't receive their own message
                    await other.send(f"{user}: {message}")
    finally:
        clients.remove(ws)
        print(f"Client {user} disconnected")

async def login_handler(ws):
    await ws.send("What is your username?")
    username = await ws.recv()
    print(f"Username received: {username}")
    await ws.send(f"Username set to: {username}")

    return username


# async def send_current_state(ws):


async def main():
    server_ip = config["server"]
    port = config["port"]
    host = config["host"]
    async with websockets.serve(handler, host , port):
        print(f"Server running on ws://{host}:{port}")
        await asyncio.Future()


if __name__ == "__main__":
    ip_config_path = os.path.join(parentdir, 'conf', 'ip_config.yaml')

    config = load_conf(ip_config_path)

    asyncio.run(main())

    # while True:
    #         try:
    #             time.sleep(1)
    #         except KeyboardInterrupt:
    #             for conn in clients():
    #                 conn.close_connection()
    #             break