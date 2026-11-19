import json
import websockets
import asyncio

# a class for managing json messages over websockets
class ws_dict_req:
    def __init__(self, username:str, password:str) -> None:
        self.username = username
        self.password = password
        self.token = 0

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

    async def close(self):
        if self.ws:
            await self.ws.close()