from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, TIMESTAMP
from sqlalchemy.sql.sqltypes import DECIMAL, JSON, INTEGER
from sqlalchemy.dialects.postgresql import UUID
from core.database import Base


class MeetingRoom(Base):
    __tablename__ = "meeting_rooms"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4) #Идентификатор
    name = Column(String, unique=True) #Название (Эверест, Байкал)
    capacity = Column(INTEGER) #Вместимость
    price_per_hour = Column(DECIMAL) #Цена за час
    equipment = Column(JSON) #Оборудование: {"projector": true, "whiteboard": true}
    floor = Column(INTEGER) #Этаж
    is_available = Column(Boolean, default=True) #Доступно для бронирования
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc)) #Дата добавления