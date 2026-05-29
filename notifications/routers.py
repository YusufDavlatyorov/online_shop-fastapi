from typing import Annotated

from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect, status
from sqlalchemy.orm import Session

from account.models import User
from account.views import decode_access_token, get_current_user, get_user_by_id
from database import SessionLocal, get_session
from notifications.models import Notification
from notifications.schemas import NotificationOut
from notifications.views import list_notifications, manager

router = APIRouter(tags=["notifications"])


@router.websocket("/ws/notifications")
async def notifications_websocket(websocket: WebSocket, token: Annotated[str, Query()]) -> None:
    try:
        payload = decode_access_token(token)
        user_id = int(payload["sub"])
        with SessionLocal() as session:
            user = await get_user_by_id(session, user_id)
            if user is None or not user.is_active:
                await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
                return
        await manager.connect(user_id, websocket)
        try:
            while True:
                await websocket.receive_text()
        except WebSocketDisconnect:
            manager.disconnect(user_id, websocket)
    except Exception:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)


@router.get("/notifications", response_model=list[NotificationOut])
async def notification_history(
    session: Annotated[Session, Depends(get_session)],
    user: Annotated[User, Depends(get_current_user)],
) -> list[Notification]:
    return await list_notifications(session, user.id)
