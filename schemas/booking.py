from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, model_validator


# ______ Бронирование ______

class BookingCreate(BaseModel):
    workspace_id: UUID | None = None
    meeting_room_id: UUID | None = None
    start_time: datetime
    end_time: datetime
    recurring: bool = False # Повторение
    recurring_days: int = 7 # Интервал дней
    recurring_weeks: int = 1 # Частота повторения


class BookingResponse(BookingCreate):
    id: UUID
    user_id: UUID
    total_price: float | None = None
    status: str
    qr_code_path: str | None = None
    checked_in_at: datetime | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
    
    @model_validator(mode="after")
    def strip_seconds(self):
        self.start_time = self.start_time.replace(second=0, microsecond=0)
        self.end_time = self.end_time.replace(second=0, microsecond=0)
        return self