import asyncio
import websockets
import sys
import os

currentdir = os.path.dirname(os.path.abspath(__file__))
parentdir = os.path.dirname(currentdir)
sys.path.insert(0, currentdir)

from ws_utils import *
from yaml_utils import load_conf # for loading yaml files


async def receive(ws, username:str):
    async for message in ws:
        print(message)
        if message.startswith("What is your username?"):
            await ws.send(username)



async def send(ws, username:str):
    while True:
        text = await asyncio.to_thread(input, f"{username}: ")
        await ws.send(text)


async def main():
    ip_config_path = os.path.join(parentdir, 'conf', 'ip_config.yaml')
    cred_config_path = os.path.join(parentdir, 'conf', 'cred_config.yaml')
    
    ip_config = load_conf(ip_config_path)
    cred_config = load_conf(cred_config_path)

    username = cred_config["username"]
    password = cred_config["password"]

    server_ip = ip_config["server"]
    conn = ws_api_connection(server_ip, username, password)
    
    
    if not await conn.establish_connection():
        print(f"ERROR: Could not establish connection to {server_ip}. Exiting.")
        return
    try:
        await asyncio.gather(receive(conn.ws, conn.username), send(conn.ws, conn.username))
    finally:
        await conn.close()
    # async with websockets.connect(server_ip) as ws:
    #     print(f"Connected to {server_ip}")
    #     await asyncio.gather(receive(ws), send(ws))
asyncio.run(main())