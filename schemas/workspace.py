from uuid import UUID
from datetime import datetime
from pydantic import BaseModel


# ______ Пространства ______

class WorkspaceBase(BaseModel):
    number: str
    type: str
    price_per_hour: float
    floor: int
    amentities: dict | None = None


class WorkspaceCreate(WorkspaceBase): # Для админа
    pass
    

class WorkspaceUpdate(BaseModel): # Для админа
    number: str | None = None
    type: str | None = None
    price_per_hour: float | None = None
    amentities: dict | None = None
    floor: int | None = None
    is_available: bool | None = None
    

class WorkspaceResponse(WorkspaceBase): # Для всех
    id: UUID
    is_available: bool
    created_at: datetime
    
    model_config = {
        "from_attributes": True
    }