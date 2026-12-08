from fastapi import Depends, HTTPException, Request
from jose import JWTError
from uuid import UUID
from typing import Optional

from src.core.security import decode_access_token
from src.adapters.storage.database import get_session
from sqlmodel.ext.asyncio.session import AsyncSession
from src.entrypoints.api.v1.auth.service import get_user_by_id
from src.adapters.storage.models import UserRecord


async def get_current_user(request: Request, session: AsyncSession = Depends(get_session)) -> UserRecord:
    # Read access_token from httpOnly cookie or Authorization header
    access_token = request.cookies.get("access_token")
    if not access_token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            access_token = auth_header.split(" ")[1]

    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        payload = decode_access_token(access_token)
        user_id = UUID(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")

    user = await get_user_by_id(user_id, session)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user


async def get_current_user_for_sse(
    request: Request,
    token: Optional[str] = None,
    session: AsyncSession = Depends(get_session)
) -> UserRecord:
    access_token = request.cookies.get("access_token")
    if not access_token:
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            access_token = auth_header.split(" ")[1]
    if not access_token and token:
        access_token = token

    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated")

    try:
        payload = decode_access_token(access_token)
        user_id = UUID(payload["sub"])
    except (JWTError, KeyError, ValueError):
        raise HTTPException(status_code=401, detail="Invalid token")

    user = await get_user_by_id(user_id, session)
    if not user:
        raise HTTPException(status_code=401, detail="User not found")

    return user
