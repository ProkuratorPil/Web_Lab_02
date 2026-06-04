from uuid import UUID
from datetime import datetime, timezone
from typing import Optional, Tuple, List
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User


async def get_users(
    session: AsyncSession, skip: int = 0, limit: int = 10
) -> Tuple[List[User], int]:
    query = select(User).where(User.deleted_at == None)
    total = await session.scalar(
        select(func.count()).where(User.deleted_at == None)
    )
    result = await session.execute(
        query.offset(skip).limit(limit).order_by(User.created_at.desc())
    )
    return result.scalars().all(), total or 0


async def get_user_by_id(
    session: AsyncSession, user_id: UUID
) -> Optional[User]:
    query = select(User).where(
        User.id == user_id, User.deleted_at == None
    )
    result = await session.execute(query)
    return result.scalar_one_or_none()


async def get_user_by_username(
    session: AsyncSession, username: str
) -> Optional[User]:
    return await session.scalar(
        select(User).where(User.username == username)
    )


async def get_user_by_email(
    session: AsyncSession, email: str
) -> Optional[User]:
    return await session.scalar(
        select(User).where(User.email == email)
    )


async def create_user(
    session: AsyncSession, user_data: dict
) -> User:
    user = User(**user_data)
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def update_user(
    session: AsyncSession, user_id: UUID, update_data: dict
) -> Optional[User]:
    user = await get_user_by_id(session, user_id)
    if not user:
        return None
    for key, value in update_data.items():
        if value is not None:
            setattr(user, key, value)
    user.updated_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(user)
    return user


async def soft_delete_user(
    session: AsyncSession, user_id: UUID
) -> bool:
    user = await session.get(User, user_id)
    if user and user.deleted_at is None:
        user.deleted_at = datetime.now(timezone.utc)
        await session.commit()
        return True
    return False