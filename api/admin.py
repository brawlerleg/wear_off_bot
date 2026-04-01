import os
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.orm import selectinload
from sqlalchemy import select, text
from dotenv import load_dotenv

# ИМПОРТ ИЗ ТВОЕЙ СТРУКТУРЫ
from app.models import Photo, User 

load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL")

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Так как запускаем из корня project/, путь просто "photos"
if not os.path.exists("photos"):
    os.makedirs("photos")
app.mount("/photos", StaticFiles(directory="photos"), name="photos")

engine = create_async_engine(DATABASE_URL)
new_session = async_sessionmaker(engine, expire_on_commit=False)

@app.get("/api/feed")
async def get_feed():
    async with new_session() as session:
        # Загружаем Photo и привязанного к нему User
        query = select(Photo).options(selectinload(Photo.user)).order_by(Photo.id.desc())
        result = await session.execute(query)
        photos = result.scalars().all()
        
        feed = []
        for p in photos:
            feed.append({
                "id": p.id,
                "file_path": p.file_path, 
                "username": p.user.username if p.user else "Unknown",
                "first_name": p.user.first_name if p.user else "User",
                "telegram_id": p.user.telegram_id if p.user else 0
            })
        return feed

@app.get("/")
async def root():
    return {"message": "Server is running!"}

@app.get("/api/debug-paths")
async def debug_paths():
    async with new_session() as session:
        result = await session.execute(select(Photo))
        photos = result.scalars().all()
        return [{"id": p.id, "file_path": p.file_path} for p in photos]
    
@app.post("/api/clear_db")
async def clear_database():
    async with new_session() as session:
        # text() позволяет выполнить чистый SQL-запрос
        await session.execute(text("TRUNCATE TABLE photos RESTART IDENTITY CASCADE;"))
        await session.commit()
    return {"message": "Таблица photos очищена!"}