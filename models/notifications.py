from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import Column, TIMESTAMP, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID
from core.database import Base


class Notifications(Base):
    __tablename__ = "notifications"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4) #Идентификатор
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False) #Ссылка на пользователя
    booking_id = Column(UUID(as_uuid=True), ForeignKey("bookings.id"), nullable=False) #Ссылка на бронь
    type = Column(Enum("reminder",
                       "confirmation",
                       "cancellation",
                       name="notification_types"), nullable=False) #Тип уведомления (reminder / confirmation / cancellation)
    channel = Column(Enum("email",
                          "push",
                          name="notification_channels"), nullable=False) #Канал (email / push)
    status = Column(Enum("pending",
                         "sent",
                         "failed",
                         name="notification_statuses"), nullable=False) #Статус
    schedule_time = Column(TIMESTAMP, nullable=False) #Запланированное время отправки
    sent_at = Column(TIMESTAMP, nullable=True) #Фактическое время отправки
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc)) #Дата создания