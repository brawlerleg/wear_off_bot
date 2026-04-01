from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from .models import User, Photo


async def get_or_create_user(
    session: AsyncSession,
    telegram_id: int,
    username: str,
    first_name: str,
):
    result = await session.execute(
        select(User).where(User.telegram_id == telegram_id)
    )

    user = result.scalar_one_or_none()

    if user:
        return user

    user = User(
        telegram_id=telegram_id,
        username=username,
        first_name=first_name,
    )

    session.add(user)
    await session.commit()
    await session.refresh(user)

    return user


async def save_photo(session, user_id, file_path):
    photo = Photo(
        user_id=user_id,
        file_path=file_path.replace("\\", "/"),  # ← добавь это
    )
    session.add(photo)
    await session.commit()
    await session.refresh(photo)
    return photo