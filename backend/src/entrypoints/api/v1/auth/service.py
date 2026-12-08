from datetime import datetime, timezone, timedelta
from uuid import UUID
from hashlib import sha256

from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from src.adapters.storage.models import UserRecord, RefreshTokenRecord


# ── User ──────────────────────────────────────────────────────────────────────

async def get_user_by_email(email: str, session: AsyncSession) -> UserRecord | None:
    result = await session.execute(select(UserRecord).where(UserRecord.email == email))
    return result.scalar_one_or_none()


async def get_user_by_id(user_id: UUID, session: AsyncSession) -> UserRecord | None:
    result = await session.execute(select(UserRecord).where(UserRecord.id == user_id))
    return result.scalar_one_or_none()


async def create_user(name: str, email: str, password_hash: str, session: AsyncSession) -> UserRecord:
    user = UserRecord(name=name, email=email, password_hash=password_hash)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


# ── Refresh Token ─────────────────────────────────────────────────────────────

def _hash_token(token: str) -> str:
    return sha256(token.encode()).hexdigest()


async def save_refresh_token(
    user_id: UUID | str,
    token: str,
    session: AsyncSession,
    expires_days: int = 30,
    device_name: str | None = None,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> RefreshTokenRecord:
    if isinstance(user_id, str):
        user_id = UUID(user_id)
    rt = RefreshTokenRecord(
        user_id=user_id,
        token_hash=_hash_token(token),
        expires_at=datetime.now(timezone.utc) + timedelta(days=expires_days),
        device_name=device_name,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    session.add(rt)
    await session.commit()
    return rt


async def verify_refresh_token(user_id: UUID | str, token: str, session: AsyncSession) -> bool:
    if isinstance(user_id, str):
        user_id = UUID(user_id)
    token_hash = _hash_token(token)
    result = await session.execute(
        select(RefreshTokenRecord).where(
            RefreshTokenRecord.user_id == user_id,
            RefreshTokenRecord.token_hash == token_hash,
            RefreshTokenRecord.revoked_at == None,
            RefreshTokenRecord.expires_at > datetime.now(timezone.utc),
        )
    )
    return result.scalar_one_or_none() is not None


async def revoke_refresh_token(user_id: UUID | str, token: str, session: AsyncSession) -> None:
    if isinstance(user_id, str):
        user_id = UUID(user_id)
    token_hash = _hash_token(token)
    result = await session.execute(
        select(RefreshTokenRecord).where(
            RefreshTokenRecord.user_id == user_id,
            RefreshTokenRecord.token_hash == token_hash,
        )
    )
    rt = result.scalar_one_or_none()
    if rt:
        rt.revoked_at = datetime.now(timezone.utc)
        session.add(rt)
        await session.commit()


async def revoke_all_user_tokens(user_id: UUID | str, session: AsyncSession) -> None:
    if isinstance(user_id, str):
        user_id = UUID(user_id)
    result = await session.execute(
        select(RefreshTokenRecord).where(
            RefreshTokenRecord.user_id == user_id,
            RefreshTokenRecord.revoked_at == None,
        )
    )
    now = datetime.now(timezone.utc)
    for rt in result.scalars().all():
        rt.revoked_at = now
        session.add(rt)
    await session.commit()
