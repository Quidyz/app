from uuid import uuid4
from sqlalchemy import Column, TIME
from sqlalchemy.sql.sqltypes import INTEGER, BOOLEAN
from sqlalchemy.dialects.postgresql import UUID
from core.database import Base


class OperatingHours(Base):
    __tablename__ = "operating_hours"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4) #Идентификатор
    day_of_week = Column(INTEGER, nullable=False) #День недели (0=Пн, 6=Вс)
    open_time = Column(TIME, nullable=False) #Время открытия
    close_time = Column(TIME, nullable=False) #Время закрытия
    is_closed = Column(BOOLEAN, default=False) #Выходной день