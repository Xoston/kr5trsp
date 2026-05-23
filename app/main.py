from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Query, HTTPException
from app.routers import tasks, users, admin
from app.rooms import manager
import os

app = FastAPI(title="Tasks & Chat API")

app.include_router(tasks.router)
app.include_router(users.router)
app.include_router(admin.router)

@app.get("/health")
def health():
    return {"status": "ok", "env": os.getenv("APP_ENV", "local")}

@app.websocket("/ws/rooms/{room_id}")
async def websocket_room(room_id: str, websocket: WebSocket, username: str = Query(...)):
    if not username or not username.strip():
        await websocket.close(code=1008, reason="Empty username")
        return
    username = username.strip()
    await manager.connect(room_id, username, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            msg_type = data.get("type")
            if msg_type == "message":
                text = data.get("text", "")
                if len(text) > 300:
                    await websocket.send_json({
                        "type": "error",
                        "detail": "Message is too long"
                    })
                    continue
                payload = {
                    "type": "message",
                    "room_id": room_id,
                    "username": username,
                    "text": text
                }
                await manager.broadcast(room_id, payload)
    except WebSocketDisconnect:
        manager.disconnect(room_id, username, websocket)
        await manager.broadcast(room_id, {
            "type": "system",
            "detail": f"{username} left the room"
        })

@app.get("/rooms/{room_id}/users")
def get_room_users(room_id: str):
    return {"room_id": room_id, "users": manager.get_users(room_id)}
