from typing import Annotated

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from account.models import User
from account.schemas import ProfileOut, ProfileUpdate, RefreshTokenIn, Token, UserLogin, UserRegister
from account.views import (
    authenticate_user,
    create_access_token,
    get_current_user,
    refresh_tokens,
    register_user,
    update_profile,
)
from database import get_session

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=ProfileOut, status_code=status.HTTP_201_CREATED)
async def signup(payload: UserRegister, session: Annotated[Session, Depends(get_session)]) -> User:
    return await register_user(session, payload)


@router.post("/login", response_model=Token)
async def login(payload: UserLogin, session: Annotated[Session, Depends(get_session)]) -> Token:
    user = await authenticate_user(session, payload.email, payload.password)
    return Token(access_token=create_access_token(user), refresh_token=create_access_token(user, refresh=True))


@router.post("/refresh", response_model=Token)
async def refresh(payload: RefreshTokenIn, session: Annotated[Session, Depends(get_session)]) -> Token:
    access_token, refresh_token = await refresh_tokens(session, payload.refresh_token)
    return Token(access_token=access_token, refresh_token=refresh_token)


@router.get("/me", response_model=ProfileOut)
async def profile(current_user: Annotated[User, Depends(get_current_user)]) -> User:
    return current_user


@router.patch("/me", response_model=ProfileOut)
async def edit_profile(
    payload: ProfileUpdate,
    session: Annotated[Session, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    return await update_profile(session, current_user, payload.full_name, payload.email)
