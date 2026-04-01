# view_db.py
import asyncio
from app.database import AsyncSessionLocal
from app.models import User, Photo

async def main():
    async with AsyncSessionLocal() as session:
        users = await session.execute(User.__table__.select())
        print("Users:", users.fetchall())

        photos = await session.execute(Photo.__table__.select())
        print("Photos:", photos.fetchall())

if __name__ == "__main__":
    asyncio.run(main())