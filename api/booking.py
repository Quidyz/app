from starlette.responses import FileResponse
from fastapi import APIRouter, HTTPException
import os
from models.bookings import Booking
from services.booking_service import (
    create_booking as create_booking_service,
    delete_booking as delete_booking_service,
    get_bookings as get_bookings_service,
    get_booking as get_booking_service,
    chekin_booking as chekin_booking_service
    )
from schemas.booking import BookingCreate, BookingResponse
from core.dependencies import DBSession, CurrentUser
from datetime import datetime
from uuid import UUID

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.post("/", response_model=BookingCreate)
async def create_booking(data: BookingCreate,
                         db: DBSession,
                         current_user: CurrentUser):
    """Создает новую бронь."""
    return create_booking_service(db, data, current_user)


@router.get("/", response_model=list[BookingResponse])
async def get_bookings(
    db: DBSession,
    current_user: CurrentUser,
    status: str | None = None,           # ?status=confirmed
    workspace_id: UUID | None = None,    # ?workspace_id=...
    meeting_room_id: UUID | None = None, # ?meeting_room_id=...
    date_from: datetime | None = None,   # ?date_from=2026-03-20
    date_to: datetime | None = None,     # ?date_to=2026-03-25
    limit: int = 10,                     # ?limit=10
    offset: int = 0                      # ?offset=0
):
    return get_bookings_service(
        db, current_user.id,
        status, workspace_id, meeting_room_id,
        date_from, date_to,
        limit, offset
    )


@router.get("/{booking_id}", response_model=BookingResponse)
async def get_booking(
    booking_id: str,
    db: DBSession,
    current_user: CurrentUser
):
    return get_booking_service(db, booking_id, current_user.id)
    
    
@router.delete("/{booking_id}")
async def delete_booking(db: DBSession,
                         booking_id: str,
                         CurrentUser: CurrentUser):
    """Удаляет бронь."""
    return delete_booking_service(db, booking_id, CurrentUser.id)


@router.get("/{booking_id}/qr")
async def get_qr_code(booking_id: str,
                      db: DBSession,
                      current_user: CurrentUser):
    booking = db.query(Booking).filter(Booking.id == booking_id).first()
    if not booking:
        raise HTTPException(status_code=404, detail="Бронь не найдена")
    
    if booking.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Нет доступа")
    
    if not booking.qr_code_path or not os.path.exists(booking.qr_code_path):
        raise HTTPException(status_code=404, detail="QR-код не найден")
    
    return FileResponse(
        path=booking.qr_code_path,
        media_type="image/png",
        filename=f"booking_{booking_id}.png"
    )
    

@router.post("/{booking_id}/checkin")
def chekin_booking(db: DBSession,
                 booking_id: str,
                 current_user: CurrentUser):
    
    return chekin_booking_service(db, booking_id, current_user.id)