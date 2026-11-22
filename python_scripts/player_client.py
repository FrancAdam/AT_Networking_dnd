import asyncio
import websockets
import sys
import os

currentdir = os.path.dirname(os.path.abspath(__file__))
parentdir = os.path.dirname(currentdir)
sys.path.insert(0, currentdir)

from ws_utils import *
from yaml_utils import load_conf # for loading yaml files

async def on_action(action, data):
    if action == "message":
        print(f"\n{data['username']}: {data['text']}")
    elif action == "user_joined":
        print(f"\n* {data['username']} joined")
    elif action == "user_left":
        print(f"\n* {data['username']} left")
    elif action == "error":
        print(f"\n! server: {data['message']}")

async def input_loop(conn):
    while True:
        text = await asyncio.to_thread(input, "> ")
        if text == "/dc" or text == "/exit" or text == "/quit":
            await conn.send_action("disconnect")
            return
        await conn.send_action("message", text=text)


async def main():
    # config paths
    ip_config_path = os.path.join(parentdir, 'conf', 'ip_config.yaml')
    cred_config_path = os.path.join(parentdir, 'conf', 'cred_config.yaml')
    # load configs
    ip_config = load_conf(ip_config_path)
    cred_config = load_conf(cred_config_path)
    # load credentials and ip_config
    # username = cred_config["username"]
    username = sys.argv[1] if len(sys.argv) > 1 else cred_config["username"]
    password = cred_config["password"]
    host = ip_config["host"]
    port = ip_config["port"]

    uri = f"ws://{host}:{port}"
    conn = ws_api_connection(uri, username, password, debug=True)
    
    print(f"Attempting conncetion of {conn} with username: {conn.username} and password: {conn.password}")
    # establish connection and if failed break + throw error
    if not await conn.establish_connection():
        print(f"ERROR: Could not establish connection to {conn.uri}. Exiting.")
        return
    try:
        if not await conn.login():
            return
        print("Logged in. Type messages, or /dc to leave.")
        tasks = [asyncio.create_task(conn.listen(on_action)),
                 asyncio.create_task(input_loop(conn))]
        await asyncio.wait(tasks, return_when=asyncio.FIRST_COMPLETED)
        for t in tasks:
            t.cancel()
    finally:
        await conn.close()


asyncio.run(main())