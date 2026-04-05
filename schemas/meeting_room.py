from uuid import UUID
from datetime import datetime
from pydantic import BaseModel


# ______ Румы ______

class MeetingRoomBase(BaseModel):
    name: str
    capacity: int
    price_per_hour: float
    floor: int
    equipment: dict
    

class MeetingRoomCreate(MeetingRoomBase): # Для админа
    pass


class MeetingRoomUpdate(BaseModel): # Для админа
    name: str | None = None
    capacity: int | None = None
    price_per_hour: float | None = None
    equipment: dict | None = None
    floor: int | None = None
    is_available: bool | None = None


class MeetingRoomResponse(MeetingRoomBase): # Для всех
    id: UUID
    is_available: bool
    created_at: datetime
    
    model_config = {
        "from_attributes": True
    }
    