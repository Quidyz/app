from uuid import UUID
from datetime import datetime
from pydantic import BaseModel


class BlockedSlotCreate(BaseModel):
    workspace_id: UUID | None = None
    meeting_room_id: UUID | None = None
    start_time: datetime
    end_time: datetime
    reason: str | None = None
    
    
class BlockedSlotResponse(BlockedSlotCreate):
    id: UUID
    created_by: UUID
    created_at: datetime

    model_config = {
        "from_attributes": True
    }
