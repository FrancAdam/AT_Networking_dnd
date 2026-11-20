import json
import websockets
import asyncio

# a class for managing json messages over websockets
class ws_dict_req:
    def __init__(self, username:str, password:str) -> None:
        self.username = username
        self.password = password
        self.token = 0


    def _base_request(self, action:str, data:dict) -> dict:
        return {
            "username": self.username,
            "password": self.password,
            "action": action,
            "data": data
        }

    def _action_lookup(self, action:str) -> bool:
        possible_actions = ["login",       # checks password and sets username
                            "message",     # sends a message
                            "disconnect",  # asks for disconnection
                            "get_state",   # gets the current state of the game
                            "set_state",   # sets the current state of the game
                            "get_config",  # gets the current configuration
                            "set_config"]  # sets the current configuration
        return action in possible_actions
    # def base_join_dict(self, )

class ws_api_connection:
    def __init__(self, server_ip_addr:str, username:str, password:str, connection_timeout:float = 5.0, debug:bool =False) -> None:
        self.server_ip = server_ip_addr
        self.username = username
        self.password = password
        self.timeout = connection_timeout
        self.debug = debug
        
        self.ws = None
        self.req  = ws_dict_req(self.username, self.password)

    async def establish_connection(self) -> bool:
        
        try:
            self.ws = await websockets.connect(self.server_ip)
            if self.debug:
                print(f"INFO: Connection established to {self.server_ip}")
            return True
        except:
            if self.debug:
                print(f"ERROR: Connection to {self.server_ip} failed.")
            return False

    async def send_dudu(self, action:str, data:dict) -> bool:
        # check if websocket connection is established
        if not self.ws:
            if self.debug:
                print(f"ERROR: No websocket connection established.")
            return False
        
        # check if action is valid
        if not self.req._action_lookup(action):
            if self.debug:
                print(f"ERROR: Action '{action}' is not a valid action.")
            return False
        
        request_dict = self.req._base_request(action, data)
        request_json = json.dumps(request_dict)
        
        try:
            await self.ws.send(request_json)
            if self.debug:
                print(f"INFO: Sent request: {request_json}")
            return True
        except Exception as e:
            if self.debug:
                print(f"ERROR: Failed to send request. Exception: {e}")
            return False

    async def receive(self) -> dict:
        if not self.ws:
            if self.debug:
                print(f"ERROR: No websocket connection established.")
            return {}
        
        try:
            response_json = await self.ws.recv()
            response_dict = json.loads(response_json)
            if self.debug:
                print(f"INFO: Received response: {response_json}")
            return response_dict
        except Exception as e:
            if self.debug:
                print(f"ERROR: Failed to receive response. Exception: {e}")
            return {}



    async def close(self):
        if self.ws:
            await self.ws.close()