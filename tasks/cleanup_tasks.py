from tasks.celery_app import app
from datetime import datetime, timezone, timedelta
from core.database import SessionLocal
from models.bookings import Booking
from uuid import UUID


@app.task(queue="cleanup")
def cancel_unpaid_bookings():

    with SessionLocal() as db:
        threshold = datetime.now(timezone.utc) - timedelta(minutes=15)
        bookings = db.query(Booking).filter(
            Booking.status == "pending",
            Booking.created_at < threshold
        ).all()

        for booking in bookings:
            booking.status = "cancelled"

        db.flush()
        db.commit()
        return f"Отменено {len(bookings)} броней"

@app.task(queue="cleanup")
def mark_no_show(booking_id: str):

    with SessionLocal() as db:
        booking = db.query(Booking).filter(Booking.id == UUID(booking_id)).first()
        
        if not booking:
            return "Бронь не найдена"
        
        if booking and booking.status == "confirmed" and not booking.checked_in_at:
            booking.status = "no_show"
            db.commit()
            return f"No-show: {booking_id}"
        return "Бронь уже обработана"