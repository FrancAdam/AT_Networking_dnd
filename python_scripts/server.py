import asyncio
import websockets
import os
import sys

from websockets.asyncio.server import broadcast
from websockets.exceptions import ConnectionClosed

currentdir = os.path.dirname(os.path.abspath(__file__))
parentdir = os.path.dirname(currentdir)
sys.path.insert(0, currentdir)

from ws_utils import make_req, parse_req, ProtocolError
from yaml_utils import load_conf

debug = False
LOGIN_TIMEOUT = 10 #how long will the server wait for login?

clients = {} # dict of websocket: username
world_state = {} # dict of object_id: object_state(also a dict)
PASSWORD = None # set in __main__ or in config, not sure yet

async def send_to(ws, action, **data):
    await ws.send(make_req(action, **data))

def send_to_all(action, exclude=None, **data):
    recipients = [ws for ws in clients if ws != exclude]
    broadcast(recipients, make_req(action, **data), text=True) # text=true forces UTF-8, turn off if it breaks things 


async def login(ws):
    try:
        raw = await asyncio.wait_for(ws.recv(), timeout=LOGIN_TIMEOUT)
        action, data = parse_req(raw, debug=debug)
    except (asyncio.TimeoutError, ProtocolError, ConnectionClosed):
        if debug:
            print(f"Error: Error when waiting for login")
        return None
    
    username = data.get("username")
    if action != "login":                   # action not login
        reason = "login required"
    elif data.get("password") != PASSWORD:  # action login but wrong password
        reason = "incorrect password"
    elif not username:                      # no username given
        reason = "username required"
    # elif username in clients.values():      # username already in use
    #     reason = "Username already in use"  # off for now
    else:
        return username                     # nothing went wrong, password is correct

    await send_to(ws, "error", message = f"Login failed: {reason}")
    return None


async def action_message(ws, data, username):
    text = data.get("text", "")
    print(f"{username}: {text}")
    send_to_all("message", exclude=ws, username=username, text=text)

async def action_send_state(ws, data, username):
    objects = data.get("objects")
    if not isinstance(objects, list):
        await send_to(ws, "error", message="send_state needs an 'objects' list")
        return
    for obj in objects:
        if isinstance(obj, dict) and "id" in obj:
            world_state[obj["id"]] = obj
    send_to_all("send_state", exclude=ws, objects=objects)

ACTION_HANDLERS = {
    "message": action_message,
    "send_state": action_send_state,
    # "move_token": action_move_token,   <- later
}

async def handler(ws):
    print(f"Connection from {ws.remote_address}")
    username = await login(ws)
    if not username:
        print(f"login returned None, closing connection from {ws.remote_address}")
        await ws.close()
        return

    clients[ws] = username
    try:
        await send_to(ws, "login_ok", username=username)
        send_to_all("user_joined", exclude=ws, username=username) #let everyone accept the current user know they joined
        print(f"{username} logged in ({len(clients)} connected)")

        async for raw in ws:
            try:
                action, data = parse_req(raw, debug=debug)
            except ProtocolError as e:
                await send_to(ws, "error", message=str(e))
                continue
        
            if action == "disconnect":
                # user asked for disconnection, stops listening and continues script
                break

            action_func = ACTION_HANDLERS.get(action)
            if action_func is None:
                await send_to(ws, "error", message=f"Unknown action: {action}")
                continue
            try:
                await action_func(ws, data, username)
            except Exception as e:
                print(f"ERROR: handling '{action}' from {username}: {e!r}")
                await send_to(ws, "error", message=f"ERROR: could not process '{action}'")
        
    except ConnectionClosed:
        pass
    finally:
        clients.pop(ws, None) #remove client from clients{} with key ws
        send_to_all("user_left", username=username)
        print(f"{username} disconnected ({len(clients)} connected)")

async def main():    
    async with websockets.serve(handler, host, port):
        print(f"Server running on ws://{host}:{port}")
        await asyncio.Future() #runs forevere

if __name__ == "__main__":
    ip_config = load_conf(os.path.join(parentdir, "conf", "ip_config.yaml"))
    cred_config = load_conf(os.path.join(parentdir, "conf", "cred_config.yaml"))
    
    port = ip_config["port"]
    host = ip_config["host"]
    debug = ip_config.get("debug", False) # set in ip_config.yaml

    PASSWORD = cred_config["password"]    # shared session password for now

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Server stopped")
        #no need for removing clients because the finally() in handler still runs