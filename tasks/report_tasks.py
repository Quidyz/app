from tasks.celery_app import app


@app.task(queue="analytics")
def daily_report():
    from core.database import SessionLocal
    from models.bookings import Booking
    from datetime import datetime, timezone
    
    
    db = SessionLocal()
    try:
        today = datetime.now(timezone.utc).date()
        start = datetime.combine(today, datetime.min.time())
        end = datetime.combine(today, datetime.max.time())
        
        #Брони за сегодня
        bookings = db.query(Booking).filter(
            Booking.created_at >= start,
            Booking.created_at <= end
        ).all()
        
        total = len(bookings)
        confirmed = len([b for b in bookings if b.status == "confirmed"])
        cancelled = len([b for b in bookings if b.status == "cancelled"])
        income = sum(float(b.total_price or 0) for b in bookings if b.status == "confirmed")

        report = {
            "total": total,
            "confirmed": confirmed,
            "cancelled": cancelled,
            "income": income
        }
        
        print(f"Отчет за сегодня: {report}")
        return report
    finally:
        db.close()