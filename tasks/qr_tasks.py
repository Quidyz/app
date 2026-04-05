from tasks.celery_app import app
import qrcode
import json
import os
from core.config import settings


@app.task(queue="qr")
def generate_qr_code(booking_id: str, user_id: str, start_time: str):
    data = json.dumps({
        "booking": booking_id,
        "user_id": user_id,
        "start_time": start_time
    
    })
    
    os.makedirs(settings.QR_OUTPUT_DIR, exist_ok=True)
    path = os.path.join(settings.QR_OUTPUT_DIR, f"{booking_id}.png")
    
    img = qrcode.make(data)
    img.save(path)
    
    # Сохраняем путь в БД
    from core.database import SessionLocal
    from models.bookings import Booking
    
    db = SessionLocal()
    try:
        booking = db.query(Booking).filter(Booking.id == booking_id).first()
        if booking:
            booking.qr_code_path = path
            db.commit()
    finally:
        db.close()
    
    return path