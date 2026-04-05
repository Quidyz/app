from fastapi import HTTPException
from sqlalchemy.orm import Session
from models.bookings import Booking
from schemas.booking import BookingCreate
from models.workspaces import Workspace
from models.meeting_rooms import MeetingRoom
from services.operating_hours_service import check_opertaing_hours
from services.availability_service import has_overtime
from tasks.notification_tasks import send_reminder
from datetime import datetime, timedelta
from uuid import UUID, uuid4
from core.cache import cache_delete, rate_limit_check


def get_bookings(db: Session, user_id: UUID,
                 status: str | None = None,
                 workspace_id: UUID | None = None,
                 meeting_room_id: UUID | None = None,
                 date_from: datetime | None = None,
                 date_to: datetime | None = None,
                 limit: int = 10,
                 offset: int = 0):
    """Получает список броней пользователя."""
    query = db.query(Booking).filter(Booking.user_id == user_id)

    if status:
        query = query.filter(Booking.status == status)
    if workspace_id:
        query = query.filter(Booking.workspace_id == workspace_id)
    if meeting_room_id:
        query = query.filter(Booking.meeting_room_id == meeting_room_id)    
    if date_from:
        query = query.filter(Booking.start_time >= date_from)
    if date_to:
        query = query.filter(Booking.end_time <= date_to)
    
    bookings = query.order_by(Booking.start_time.desc()).offset(offset).limit(limit).all()
    return bookings


def get_booking(db: Session, booking_id: str, user_id: UUID):
    """Получает конкретную бронь по ID."""
    booking = db.query(Booking).filter(Booking.id == UUID(booking_id)).first()
    
    if not booking:
        raise HTTPException(status_code=404, detail="Бронь не найдена")
    
    if booking.user_id != user_id:
        raise HTTPException(status_code=403, detail="Нет доступа")
    
    return booking


def get_booking_object(db: Session, data: BookingCreate):
    """Получает конкретную бронь по ID."""
    if data.meeting_room_id:
        obj = db.query(MeetingRoom).filter(MeetingRoom.id == data.meeting_room_id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Комната не найдена")
    elif data.workspace_id:
        obj = db.query(Workspace).filter(Workspace.id == data.workspace_id).first()
        if not obj:
            raise HTTPException(status_code=404, detail="Пространство не найдено")
    else:
        raise HTTPException(status_code=400, detail="Не указан идентификатор объекта")

    if not obj.is_available:
        raise HTTPException(status_code=400, detail="Объект занят")

    if data.start_time >= data.end_time:
        raise HTTPException(status_code=400, detail="Время окончания должно быть больше времени начала")
        
    if (data.end_time - data.start_time) <= timedelta(minutes=30):
        raise HTTPException(status_code=400, detail="Время бронирования должно быть не менее 30 минут")

    return obj
    
    
def create_booking(db: Session, data: BookingCreate, user_id: UUID):
    """Создает новую бронь."""
    obj = get_booking_object(db, data)
    check_opertaing_hours(db, data.start_time, data.end_time)
    has_overtime(db, data.start_time, data.end_time,
             workspace_id=data.workspace_id,
             meeting_room_id=data.meeting_room_id)
    
    recurring_group_id = uuid4() if data.recurring else None
    bookings = []
    
    dates = [data.start_time]
    if data.recurring:
        for i in range(1, data.recurring_weeks * (7 // data.recurring_days)):
            dates.append(data.start_time + timedelta(days=data.recurring_days * i))
    
    duration = (data.end_time - data.start_time).total_seconds() / 3600
    total_price = duration * float(obj.price_per_hour)
    
    for start in dates:
        end = start + (data.end_time - data.start_time)
        
        db_booking = Booking(
            user_id=user_id.id,
            meeting_room_id=data.meeting_room_id,
            workspace_id=data.workspace_id,
            start_time=start,
            end_time=end,
            total_price=total_price,
            recurring_group_id=recurring_group_id
        )

        db.add(db_booking)
        bookings.append(db_booking)
    
    if not rate_limit_check(f"booking:create:{user_id}", limit=5, period=3600):
        raise HTTPException(status_code=429, detail="Превышено количество запросов")

    db.commit()
    for booking in bookings:
        db.refresh(booking)
       
    cache_delete("workspaces:list")
    cache_delete("meeting_rooms:list")
    
    from tasks.qr_tasks import generate_qr_code
    generate_qr_code.delay(
        booking_id=str(db_booking.id),
        user_id=str(db_booking.user_id),
        start_time=str(db_booking.start_time),
    )
    
    from tasks.cleanup_tasks import mark_no_show
    mark_no_show.apply_async(
        args=[str(db_booking.id)],
        eta=db_booking.start_time + timedelta(minutes=15)
    )
    
    send_reminder.apply_async(
        args=[str(db_booking.id)],
        eta=db_booking.start_time - timedelta(minutes=30)
        )
    
    return bookings[0]


def delete_booking(db: Session, booking_id: UUID, user_id: UUID):
    """Удаляет бронь."""
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    
    if not booking:
        raise HTTPException(status_code=404, detail="Бронь не найдена")
    
    if booking.user_id != user_id:
        raise HTTPException(status_code=403, detail="Нет доступа")
    
    if booking.status == "cancelled":
        raise HTTPException(status_code=400, detail="Бронь уже отменена")
    
    now = datetime.utcnow()
    time_until_start = booking.start_time - now
    
    if time_until_start < timedelta(hours=2):
        raise HTTPException(status_code=400, detail="Отмена возможна за 2+ часа до начала")

    
    booking.status = "cancelled"
    db.commit()
    
    cache_delete("workspace:list")
    cache_delete("meeting_room:list")
    
    return {"detail": "Бронь отменена"}
    

def chekin_booking(db: Session, booking_id: UUID, user_id: UUID):
    booking = db.query(Booking).filter(Booking.id == UUID(booking_id)).first()
    
    if not booking:
        raise HTTPException(status_code=404, detail="Бронь не найдена")
    
    if booking.user_id != user_id:
        raise HTTPException(status_code=403, detail="Нет доступа")
    
    if booking.status != "confirmed":
        raise HTTPException(status_code=400, detail="Бронь не может быть отмечена как 'checked_in'")
    
    if booking.checked_in_at:
        raise HTTPException(status_code=400, detail="Приход уже отмечен.")
    
    booking.checked_in_at = datetime.utcnow()
    booking.status = "confirmed"
    
    db.commit()
    db.refresh(booking)
    return booking