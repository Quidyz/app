from fastapi import HTTPException
from sqlalchemy.orm import Session
from models.meeting_rooms import MeetingRoom
from schemas.meeting_room import MeetingRoomCreate, MeetingRoomUpdate
from core.cache import cache_get, cache_set, cache_delete
from schemas.meeting_room import MeetingRoomResponse


CACHE_KEY = "meeting_room:list"


def get_meeting_rooms(db: Session):
    """Получает список рабочих комнат для пользователя."""
    cached = cache_get(CACHE_KEY)
    if cached:
        return cached
    
    meeting_rooms = db.query(MeetingRoom).filter(MeetingRoom.is_available).all()
    data = [MeetingRoomResponse.model_validate(m).model_dump(mode="json") for m in meeting_rooms]
    cache_set(CACHE_KEY, data)
    return data


def get_meeting_room(db: Session, meeting_room_id: str):
    """Получает конкретную комнату по ID."""
    meeting_room = db.query(MeetingRoom).filter(MeetingRoom.id == meeting_room_id).first()
    if not meeting_room:
        raise HTTPException(status_code=404, detail="Комната не найдена")
    return meeting_room


def create_meeting_room(db: Session, data: MeetingRoomCreate):
    """Создает новую комнату."""
    db_meeting_room = MeetingRoom(
        name=data.name,
        capacity=data.capacity,
        price_per_hour=data.price_per_hour,
        floor=data.floor,
        equipment=data.equipment,
    )
    db.add(db_meeting_room)
    db.commit()
    cache_delete(CACHE_KEY)
    db.refresh(db_meeting_room)
    return db_meeting_room


def update_meeting_room(db: Session, meeting_room_id: str, data: MeetingRoomUpdate):
    """Обновляет комнату."""
    meeting_room = db.query(MeetingRoom).filter(MeetingRoom.id == meeting_room_id).first()
    if not meeting_room:
        raise HTTPException(status_code=404, detail="Комната не найдена")
    
    if data.name is not None:
        meeting_room.name = data.name
    
    if data.price_per_hour is not None:
        meeting_room.price_per_hour = data.price_per_hour
        
    if data.floor is not None:
        meeting_room.floor = data.floor
        
    if data.capacity is not None:
        meeting_room.capacity = data.capacity
    
    if data.equipment is not None:
        meeting_room.equipment = data.equipment
        
    if data.is_available is not None:
        meeting_room.is_available = data.is_available

    db.commit()
    db.refresh(meeting_room)
    return meeting_room


def delete_meeting_room(db: Session, meeting_room_id: str):
    """Удаляет комнату."""
    db.query(MeetingRoom).filter(MeetingRoom.id == meeting_room_id).delete()
    db.commit()
    return {"detail": "OK"}
