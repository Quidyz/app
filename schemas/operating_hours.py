from datetime import time
from pydantic import BaseModel


# ______ Бронирование ______

class OperatingHoursCreate(BaseModel):
    day_of_week: int
    open_time: time   # "09:00:00"
    close_time: time  # "22:00:00"
    is_closed: bool = False


class OperatingHoursUpdate(BaseModel):
    open_time: time | None = None
    close_time: time | None = None
    is_closed: bool | None = None
