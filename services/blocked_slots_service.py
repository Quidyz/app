from sqlalchemy.orm import Session
from fastapi import HTTPException
from uuid import UUID
from schemas.blocked_slots import BlockedSlotCreate
from models.blocked_slots import BlockedSlots


def create_blocked_slot(db: Session, data: BlockedSlotCreate, admin_id: UUID):
    slot = BlockedSlots(
        workspace_id=data.workspace_id,
        meeting_room_id=data.meeting_room_id,
        start_time=data.start_time,
        end_time=data.end_time,
        reason=data.reason,
        created_by=admin_id
    )
    db.add(slot)
    db.commit()
    db.refresh(slot)
    return slot


def delete_blocked_slot(db: Session, slot_id: UUID):
    slot = db.query(BlockedSlots).filter(BlockedSlots.id == slot_id).first()
    if not slot:
        raise HTTPException(status_code=404, detail="Блок не найден")
    db.delete(slot)
    db.commit()
    return {"detail": "OK"}