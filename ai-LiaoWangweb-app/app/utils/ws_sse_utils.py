import asyncio
import websockets

class WebSocketServer:
    def __init__(self):
        self.clients = set()
    
    async def handle_client(self, websocket, path):
        self.clients.add(websocket)
        try:
            async for message in websocket:
                await self.broadcast(message)
        finally:
            self.clients.remove(websocket)
    
    async def broadcast(self, message):
        if self.clients:
            await asyncio.gather(*(client.send(message) for client in self.clients))

class SSEManager:
    def __init__(self):
        self.clients = set()
    
    def add_client(self, client):
        self.clients.add(client)
    
    def remove_client(self, client):
        self.clients.remove(client)
    
    def send_event(self, event_type, data):
        for client in self.clients:
            client.send(f"event: {event_type}\ndata: {data}\n\n")