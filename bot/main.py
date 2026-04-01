import os

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message
from aiogram.enums import ContentType

from app.config import BOT_TOKEN, PHOTOS_DIR
from app.database import AsyncSessionLocal
from app.crud import get_or_create_user, save_photo


bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


@dp.message(F.content_type == ContentType.PHOTO)
async def handle_photo(message: Message):
    photo = message.photo[-1]

    file = await bot.get_file(photo.file_id)

    file_path = os.path.join(
        PHOTOS_DIR,
        f"{photo.file_unique_id}.jpg",
    )

    await bot.download_file(
        file.file_path,
        destination=file_path,
    )

    async with AsyncSessionLocal() as session:
        user = await get_or_create_user(
            session=session,
            telegram_id=message.from_user.id,
            username=message.from_user.username,
            first_name=message.from_user.first_name,
        )

        await save_photo(
            session=session,
            user_id=user.id,
            file_path=file_path,
        )

    await message.answer("слишком блять сексуально получиться, иди нахуй, опездол")


async def start_bot():
    await dp.start_polling(bot)