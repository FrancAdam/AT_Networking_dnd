import json
import websockets
import asyncio

LOGIN_TIMEOUT = 10  # how long to wait for login response from server

ACTIONS = {
    "login",        # client - server: username + password
    "login_ok",     # server - client
    "message",      # chat text (client - server, then server - others)
    "disconnect",   # client asks to leave
    "user_joined",  # server - client
    "user_left",    # server - client
    "error",        # server - client
    # later: "get_state", "set_state", "token_move", "object_add" etc.
    # most will probably be coded in C# in unity
}

class ProtocolError(Exception):
    """Raised when a received message isn't valid protocol JSON."""

def make_req(action: str, **data) -> str:
    if action not in ACTIONS:
        raise ValueError(f"unknown action: {action}")
    return json.dumps({"action": action, "data": data})

def parse_req(raw, debug=False):
    try:
        req = json.loads(raw)
    except json.JSONDecodeError:
        raise ProtocolError("invalid JSON")
    if debug:
        print(f"DEBUG: {raw}")
    if not isinstance(req, dict) or "action" not in req:
        raise ProtocolError("missing 'action'")
    data = req.get("data", {})
    if not isinstance(data, dict):
        raise ProtocolError("'data' must be an object")
    return req["action"], data # is a dict with action and data keys


class ws_api_connection:
    def __init__(self, uri:str, username:str, password:str, debug:bool =False) -> None:
        self.uri = uri
        self.username = username
        self.password = password
        self.debug = debug
        self.ws = None

    async def establish_connection(self) -> bool:
        
        try:
            self.ws = await websockets.connect(self.uri, open_timeout=5)
        except Exception as e:
            print(f"ERROR: could not connect to {self.uri}: {e!r}")
            return False
        if self.debug:
            print(f"INFO: Connection established to {self.uri}")
        return True

    async def send_action(self, action:str, **data) -> bool:
        # check if websocket connection is established
        if not self.ws:
            if self.debug:
                print(f"ERROR: No websocket connection established.")
            return False
        try:
            request = make_req(action,**data)
            if self.debug:
                print(f"DEBUG: {request}")
            await self.ws.send(request)
            return True
        except Exception as e:
            print(f"ERROR: failed to send action {action} with data {data}")
            return False

    async def login(self) -> bool:
        # send a login request with username and password
        if not await self.send_action("login", username=self.username, password=self.password):
            return False
        try: # wait for the response for set time, parse action and data from response
            raw = await asyncio.wait_for(self.ws.recv(), timeout=LOGIN_TIMEOUT)
            action, data = parse_req(raw)
        except Exception as e:
            print(f"Error: login failed: {e!r}")
            return False
        
        if action == "login_ok":
            return True
        print(f"Login rejected: {data.get('message', action)}")
        return False

    async def listen(self, handler) -> None:
        """The ONLY place that reads from the socket. handler(action, data) is awaited."""
        async for raw in self.ws:
            try:
                action, data = parse_req(raw)
            except ProtocolError:
                continue
            await handler(action, data)


    async def close(self):
        if self.ws:
            await self.ws.close()