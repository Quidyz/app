from uuid import uuid4
from datetime import datetime, timezone
from sqlalchemy import Column, String, Enum, TIMESTAMP, ForeignKey
from sqlalchemy.sql.sqltypes import DECIMAL
from sqlalchemy.dialects.postgresql import UUID
from core.database import Base


class Booking(Base):
    __tablename__ = "bookings"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid4) #Идентификатор
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id")) #Ссылка на пользователя
    workspace_id = Column(UUID(as_uuid=True), ForeignKey("workspaces.id"), nullable=True) #Ссылка на рабочее место
    meeting_room_id = Column(UUID(as_uuid=True), ForeignKey("meeting_rooms.id"), nullable=True) #Ссылка на переговорную
    start_time = Column(TIMESTAMP) #Время начала
    end_time = Column(TIMESTAMP) #Время окончания
    total_price = Column(DECIMAL) #Итоговая стоимость
    status = Column(Enum("pending", 
                         "confirmed",
                         "cancelled",
                         "completed",
                         "no_show",
                        name="booking_statuses"), default="pending") #Статус бронирования
    qr_code_path = Column(String, nullable=True) #Путь к QR-коду
    checked_in_at = Column(TIMESTAMP, nullable=True) #Время прихода
    recurring_group_id = Column(UUID(as_uuid=True), nullable=True, default=uuid4) #ID группы повторяющихся броней
    created_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc)) #Дата создания