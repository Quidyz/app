from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from core.database import Base


class User(Base):
    __tablename__ = "users"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4) #Идентификатор
    email = Column(String, unique=True) #Email пользователя
    hashed_password = Column(String) #Хэш пароля
    full_name = Column(String) #Полное имя
    phone = Column(String) #Телефон
    role = Column(Enum("admin",
                       "user",
                       name="user_roles"), default="user") #Роль пользователя
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc)) #Дата регистрации
    is_active = Column(Boolean, default=True) #Активен ли аккаунт