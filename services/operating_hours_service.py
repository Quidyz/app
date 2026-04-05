from fastapi import HTTPException
from datetime import datetime
from models.operating_hours import OperatingHours
from sqlalchemy.orm import Session
from core.cache import cache_get, cache_set, cache_delete


def get_operating_hours(db: Session, day: int):
    """Получает часы работы по дню недели."""
    key = f"operating_hours:{day}"
    cached = cache_get(key)
    if cached:
        return cached

    hours = db.query(OperatingHours).filter(OperatingHours.day_of_week == day).first()

    if hours:
        cache_set(key, {
            "day_of_week": hours.day_of_week,
            "open_time": hours.open_time.isoformat(),
            "close_time": hours.close_time.isoformat(),
            "is_closed": hours.is_closed,
        }, expire=3600)
    return hours


def check_opertaing_hours(db: Session, start_time: datetime, end_time: datetime):
    day = start_time.weekday()
    hours = get_operating_hours(db, day)

    if not hours:
        raise HTTPException(status_code=400, detail="Выходной день")

    if hours.is_closed if isinstance(hours, OperatingHours) else hours["is_closed"]:
        raise HTTPException(status_code=400, detail="Выходной день")

    open_time = hours.open_time if isinstance(hours, OperatingHours) else datetime.fromisoformat(hours["open_time"]).time()
    close_time = hours.close_time if isinstance(hours, OperatingHours) else datetime.fromisoformat(hours["close_time"]).time()

    if start_time.time() < open_time:
        raise HTTPException(status_code=400, detail="Коворкинг еще не открыт")

    if end_time.time() > close_time:
        raise HTTPException(status_code=400, detail="Коворкинг уже закрыт")
    
    
def update_operating_hours(db: Session, day_of_week: int, data):
    """Обновляет часы работы по дню недели."""
    operating_hours_db = db.query(OperatingHours).filter(OperatingHours.day_of_week == day_of_week).first()
    
    if data.open_time is not None:
        operating_hours_db.open_time = data.open_time
    
    if data.close_time is not None:
        operating_hours_db.close_time = data.close_time 
        
    if data.is_closed is not None:
        operating_hours_db.is_closed = data.is_closed
        
    db.commit()
    db.refresh(operating_hours_db)
    cache_delete(f"operating_hours:{day_of_week}")
    return operating_hours_db


def set_operating_hours(db: Session, data):
    """Устанавливает часы работы по дню недели."""
    db_operating_hours = OperatingHours(
        day_of_week=data.day_of_week,
        open_time=data.open_time,
        close_time=data.close_time,
        is_closed=data.is_closed
    )
    db.add(db_operating_hours)
    db.commit()
    db.refresh(db_operating_hours)
    cache_delete(f"operating_hours:{data.day_of_week}")
    return db_operating_hours
    