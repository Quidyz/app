from fastapi import APIRouter, HTTPException
from models.meeting_rooms import MeetingRoom
from schemas.meeting_room import MeetingRoomResponse
from core.dependencies import DBSession
from services.availability_service import get_available_status
from datetime import date


router = APIRouter(prefix="/meeting-rooms", tags=["meeting-rooms"])


@router.get("/", response_model=list[MeetingRoomResponse])
async def get_meeting_rooms(db: DBSession):
    return db.query(MeetingRoom).filter(MeetingRoom.is_available).all()


@router.get("/{meeting_room_id}/availability")
async def get_meeting_room_availability(meeting_room_id: str, date: date, db: DBSession):
    return get_available_status(db, date, meeting_room_id=meeting_room_id)


@router.get("/{meeting_room_id}", response_model=MeetingRoomResponse)
async def get_meeting_room(meeting_room_id: str,
                           db: DBSession):
    meeting_room = db.query(MeetingRoom).filter(MeetingRoom.id == meeting_room_id).first()
    
    if not meeting_room:
        raise HTTPException(status_code=404, detail="Комната не найдена")
    
    return meeting_room