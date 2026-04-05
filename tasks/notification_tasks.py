from tasks.celery_app import app


@app.task(queue="notifications")
def send_reminder(booking_id: str):
    from core.database import SessionLocal
    from models.bookings import Booking
    from models.notifications import Notifications
    from uuid import UUID
    from datetime import datetime, timezone
    
    
    db = SessionLocal()
    try:
        booking = db.query(Booking).filter(Booking.id == UUID(booking_id)).first()
        if not booking or booking.status != "cancelled":
            return "Бронь не найдена или уже отменена"
        
        notification = Notifications(
            booking_id=booking.id,
            user_id=booking.user_id,
            type="reminder",
            channel="email",
            status="sent",
            schedule_time=booking.start_time,
            sent_at=datetime.now(timezone.utc)
        )
        
        db.add(notification)
        db.commit()
        
        print(f"Напоминание о бронировании {booking_id} отправлено пользователю {booking.user_id}")
        return f"Напоминание отправлено: {booking_id}"
    finally:
        db.close()