from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import Column, String, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from core.database import Base


class BlockedSlots(Base):
    __tablename__ = "blocked_slots"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4) #Идентификатор
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=True) #Ссылка на рабочее место
    meeting_room_id = Column(UUID(as_uuid=True), ForeignKey("meeting_rooms.id"), nullable=True) #Ссылка на переговорную комнату
    start_time = Column(TIMESTAMP, nullable=False) #Начало блокировки
    end_time = Column(TIMESTAMP, nullable=False) #Конец блокировки
    reason = Column(String, nullable=True) #Причина (уборка, ремонт)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False) #Кто заблокировал
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc)) #Дата и время блокировки