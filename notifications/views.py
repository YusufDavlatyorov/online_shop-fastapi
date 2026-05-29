from fastapi import WebSocket
from sqlalchemy import select
from sqlalchemy.orm import Session

from notifications.models import Notification


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: dict[int, list[WebSocket]] = {}

    async def connect(self, user_id: int, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.setdefault(user_id, []).append(websocket)

    def disconnect(self, user_id: int, websocket: WebSocket) -> None:
        connections = self.active_connections.get(user_id, [])
        if websocket in connections:
            connections.remove(websocket)
        if not connections and user_id in self.active_connections:
            del self.active_connections[user_id]

    async def send_to_user(self, user_id: int, payload: dict[str, int | str | bool]) -> None:
        connections = list(self.active_connections.get(user_id, []))
        for websocket in connections:
            try:
                await websocket.send_json(payload)
            except Exception:
                self.disconnect(user_id, websocket)


manager = ConnectionManager()


async def create_notification(session: Session, user_id: int, message: str) -> Notification:
    notification = Notification(user_id=user_id, message=message)
    session.add(notification)
    session.commit()
    session.refresh(notification)
    await manager.send_to_user(
        user_id,
        {
            "id": notification.id,
            "user_id": notification.user_id,
            "message": notification.message,
            "is_read": notification.is_read,
            "created_at": notification.created_at.isoformat(),
        },
    )
    return notification


async def list_notifications(session: Session, user_id: int) -> list[Notification]:
    result = session.execute(
        select(Notification).where(Notification.user_id == user_id).order_by(Notification.id.desc())
    )
    return list(result.scalars().all())
