from fastapi import WebSocket
from typing import Dict, List

class RoomManager:
    def __init__(self):
        self.rooms: Dict[str, List[tuple]] = {}

    async def connect(self, room_id: str, username: str, websocket: WebSocket):
        await websocket.accept()
        if room_id not in self.rooms:
            self.rooms[room_id] = []
        self.rooms[room_id].append((username, websocket))
        await self.broadcast(room_id, {
            "type": "system",
            "detail": f"{username} joined the room"
        })

    def disconnect(self, room_id: str, username: str, websocket: WebSocket):
        if room_id in self.rooms:
            self.rooms[room_id] = [(u, ws) for u, ws in self.rooms[room_id] if ws != websocket]
            if not self.rooms[room_id]:
                del self.rooms[room_id]

    async def broadcast(self, room_id: str, payload: dict):
        if room_id not in self.rooms:
            return
        for _, ws in self.rooms[room_id]:
            try:
                await ws.send_json(payload)
            except Exception:
                pass

    def get_users(self, room_id: str) -> List[str]:
        if room_id not in self.rooms:
            return []
        return [username for username, _ in self.rooms[room_id]]

manager = RoomManager()
