from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import Column, String, Boolean, Enum, TIMESTAMP
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql.sqltypes import DECIMAL, JSON, INTEGER
from core.database import Base


class Workspace(Base):
    __tablename__ = "workspaces"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4) #Идентификатор
    number = Column(String, unique=True) #Номер места (A-12, B-05)
    type = Column(Enum("open_space", "private_desk", "phone_booth", name="workspace_types")) #Тип места
    price_per_hour = Column(DECIMAL) #Цена за час
    amenities = Column(JSON) #Удобства: {"monitor": true, "window": true}
    floor = Column(INTEGER) #Этаж
    is_available = Column(Boolean, default=True) #Доступно для бронирования
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc)) #Дата добавления
    