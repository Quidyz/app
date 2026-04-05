from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from core.config import settings


#Подключение к PosgreSQL
engine = create_engine(
    settings.DATABASE_URL,  # строка подключения из .env
    pool_pre_ping=True,     # проверяет соединение перед каждым запросом
    pool_size=10,           # сколько соединений держать открытыми постоянно
    max_overflow=20,        # сколько дополнительных можно открыть при нагрузке
)

#Создание сессии
SessionLocal = sessionmaker(
    bind=engine,        # к какому engine привязать
    autocommit=False,   # не сохранять автоматически — db.commit() нам на что?
    autoflush=False,    # не отправлять запросы автоматически
)

#Базовый класс для моделей
class Base(DeclarativeBase):
    pass

#Dependency для получения сессии в роутерах
def get_db():
    db = SessionLocal()  # открываем сессию
    try:
        yield db         # отдаём в роутер
    finally:
        db.close()       # закрываем после ответа — даже если была ошибка