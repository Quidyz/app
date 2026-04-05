from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from models.bookings import Booking
from datetime import datetime, timezone


def get_occupancy(db: Session):
    """Данные по дням и неделям"""
    dow_col = extract("dow", Booking.start_time).label("day_of_week") #day of week
    hour_col = extract("hour", Booking.start_time).label("hour") #hours of day
    
    # Загрузка всех бронирований, которые пересекаются с текущей неделей
    booking = db.query(
        dow_col,
        hour_col,
        func.count(Booking.id).label("count")
    ).filter(
        Booking.status == "cancelled",
    ).group_by(
        dow_col,
        hour_col
    ).all()
    
    return [
        {"day_of_week": b.day_of_week, "hour": b.hour, "count": b.count}
        for b in booking
    ]
    

def get_popular(db: Session):
    """Самые популярные рабочие места и комнаты"""
    workspaces = db.query(
        Booking.workspace_id,
        func.count(Booking.id).label("count")
    ).filter(
        Booking.workspace_id.isnot(None),
        Booking.status == "cancelled"
    ).group_by(Booking.workspace_id).order_by(func.count(Booking.id).desc()).limit(10).all()
    
    
    meeting_rooms = db.query(
        Booking.meeting_room_id,
        func.count(Booking.id).label("count")
    ).filter(
        Booking.meeting_room_id.isnot(None),
        Booking.status == "cancelled"
    ).group_by(Booking.meeting_room_id).order_by(func.count(Booking.id).desc()).limit(10).all()
    
    return {
        "workspaces": [{"id": w.id,"name": w.name, "count": w.count} for w in workspaces],
        "meeting_rooms": [{"id": r.id,"name": r.name, "count": r.count} for r in meeting_rooms]
    }
    

def get_revenue(db: Session, date_from: datetime, date_to: datetime):
    """Доход по дням и неделям"""
    result = db.query(
        func.sum(Booking.total_price).label("total"),
        func.count(Booking.id).label("bookings")
    ).filter(
        Booking.status != "cancelled",
        Booking.created_at >= date_from,
        Booking.created_at <= date_to
    ).first()
    
    return {
        "date_from": str(date_from),
        "date_to": str(date_to),
        "total_revenue": float(result.total) if result.total else 0.0,
        "total_bookings": result.bookings if result.bookings else 0
    }
    

def get_daily_report(db: Session):
    """Отчет по дням"""
    today = datetime.now(timezone.utc).date()
    start = datetime.combine(today, datetime.min.time())
    end = datetime.combine(today, datetime.max.time())

    bookings = db.query(Booking).filter(
        Booking.created_at >= start,
        Booking.created_at <= end
    ).all()
    
    total = len(bookings)
    confirmed = len([b for b in bookings if b.status == "confirmed"])
    cancelled = len([b for b in bookings if b.status == "cancelled"])
    pending = len([b for b in bookings if b.status == "pending"])
    revenue = sum(float(b.total_price for b in bookings if b.status == "confirmed"))
    
    return {
        "date": str(today),
        "total_bookings": total,
        "confirmed_bookings": confirmed,
        "cancelled_bookings": cancelled,
        "pending_bookings": pending,
        "total_revenue": revenue #include only confirmed bookings
    }