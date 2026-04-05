from models.bookings import Booking
from models.operating_hours import OperatingHours
from models.blocked_slots import BlockedSlots
from sqlalchemy.orm import Session
from datetime import datetime, date, timedelta
from fastapi import HTTPException


def get_available_status(db: Session, target_date: date,
                         workspace_id=None, meeting_room_id=None):
    hours = db.query(OperatingHours).filter(
        OperatingHours.day_of_week == target_date.weekday()
        ).first()
    
    if not hours or hours.is_closed:
        return {"is_available": False, "reason": "Выходной день"}
    
    # 1 слот = 30 минут
    slots = []
    current = datetime.combine(target_date, hours.open_time)
    close = datetime.combine(target_date, hours.close_time)
    while current + timedelta(minutes=30) <= close:
        end_slot = current + timedelta(minutes=30)
        query = has_overtime(db, current, end_slot,
                             workspace_id, meeting_room_id)
        
        slots.append({
            "start_time": current.time(),
            "end_time": end_slot.time(),
            "is_available": query.first() is None
        })
        current += timedelta(minutes=30)
        
    return {"is_available": True, "slots": slots}


def has_overtime(db: Session, start_time, end_time,
                 workspace_id=None, meeting_room_id=None):
        print(f"Checking overlap: {start_time} - {end_time}, workspace={workspace_id}, room={meeting_room_id}")
        query = db.query(Booking).filter(
            Booking.status != "cancelled",
            Booking.start_time < end_time,
            Booking.end_time > start_time
        )
        
        blocked_query = db.query(BlockedSlots).filter(
            BlockedSlots.start_time < end_time,
            BlockedSlots.end_time > start_time
        )
        
        if workspace_id:
            query = query.filter(Booking.workspace_id == workspace_id)
            blocked_query = blocked_query.filter(BlockedSlots.workspace_id == workspace_id)
        if meeting_room_id:
            query = query.filter(Booking.meeting_room_id == meeting_room_id)
            blocked_query = blocked_query.filter(BlockedSlots.meeting_room_id == meeting_room_id)
            
        result = query.first()
        print(f"Found booking: {result}")
        if result or blocked_query.first():
            raise HTTPException(status_code=400, detail="Место уже занято на это время")
        # return query.first() is not None
        return False
    

    