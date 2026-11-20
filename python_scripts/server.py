import asyncio
import websockets
import os
import sys

currentdir = os.path.dirname(os.path.abspath(__file__))
parentdir = os.path.dirname(currentdir)
sys.path.insert(0, currentdir)

from ws_utils import *
from yaml_utils import load_conf

clients = set()

async def handler(ws):
    clients.add(ws)
    server = ws_api_connection("server_ip", "server", "server_password", debug=True)
    print(f"Client connected, initiating login:")
    print(f"Client {ws.remote_address} connected, total clinets: {len(clients)}")
    user = await login_handler(ws)

    try:
        async for packet in ws:
            request = server.receive(packet)
            data = request.get("data", {})
            action = request.get("action", "")
            print(f"Received: from {user}: {action} with data: {data}")
            if (action == "disconnect"):
                print(f"Client {user} requested disconnection")
                await ws.close()
                break
            print(f"{user}: {message}")
            # send to everyone else
            for other in clients:
                if other != ws: # make sure the sender don't receive their own message
                    await other.send(f"{user}: {message}")
    finally:
        clients.remove(ws)
        print(f"Client {user} disconnected")

async def login_handler(ws):
    print(f"Asking {ws.remote_address} for username")
    # await ws.send("What is your username?")
    username = await ws.recv()
    print(f"Username received: {username}")
    await ws.send(f"Username set to: {username}")

    return username

async def close_all_connections():
    for conn in clients:
        await conn.close()
# async def send_current_state(ws):


async def interrupt_handler():
    while True:
        try:
            await asyncio.sleep(1)
        except KeyboardInterrupt:
            await close_all_connections()
            break

async def main():
    server_ip = ip_config["server"]
    port = ip_config["port"]
    host = ip_config["host"]
    async with websockets.serve(handler, host , port):
        print(f"Server running on ws://{host}:{port}")
        await asyncio.Future()


if __name__ == "__main__":
    ip_config = load_conf(os.path.join(parentdir, "conf", "ip_config.yaml"))
    cred_config = load_conf(os.path.join(parentdir, "conf", "cred_config.yaml"))

    PASSWORD = cred_config["password"]    # shared session password for now

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Server stopped")
        asyncio.run(close_all_connections())