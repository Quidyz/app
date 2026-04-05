from schemas.operating_hours import OperatingHoursUpdate
from fastapi import APIRouter, HTTPException
from uuid import UUID
from models.users import User
from schemas.workspace import WorkspaceCreate, WorkspaceUpdate
from schemas.meeting_room import MeetingRoomCreate, MeetingRoomUpdate
from schemas.operating_hours import OperatingHoursCreate
from schemas.blocked_slots import BlockedSlotCreate, BlockedSlotResponse
from services.operating_hours_service import (
    set_operating_hours as set_hours,
    update_operating_hours as update_hours
    )
from services.wokrspace_service import (
    create_workspace as ws_create,
    update_workspace as ws_update,
    delete_workspace as ws_delete
)
from services.meeting_room_service import (
    create_meeting_room as meeting_room_create,
    update_meeting_room as meeting_room_update,
    delete_meeting_room as meeting_room_delete
)
from services.blocked_slots_service import (
    create_blocked_slot as bs_create,
    delete_blocked_slot as bs_delete
)
from services.analytics_service import (
    get_occupancy, get_popular, get_revenue, get_daily_report
)
from datetime import datetime, timezone

from core.dependencies import DBSession, AdminUser


router = APIRouter(prefix="/admin")


# __________ Рабочие пространства __________

@router.post("/workspaces", response_model=WorkspaceCreate, tags=["workspaces"])
async def create_workspace(data: WorkspaceCreate,
                           db: DBSession,
                           admin: AdminUser):
    """Создает новое рабочее пространство."""
    return ws_create(db, data)


@router.put("/workspaces/{workspace_id}", response_model=WorkspaceUpdate, tags=["workspaces"])
async def update_workspace(workspace_id: str,
                           data: WorkspaceUpdate,
                           db: DBSession,
                           admin: AdminUser):
    """Обновляет существующее рабочее пространство."""
    return ws_update(db, workspace_id, data)


@router.delete("/workspaces/{workspace_id}", tags=["workspaces"])
async def delete_workspace(workspace_id: str,
                           db: DBSession,
                           admin: AdminUser):
    """Удаляет рабочее пространство."""
    return ws_delete(db, workspace_id)

# ________________ Румы _________________

@router.post("/meeting-rooms", response_model=MeetingRoomCreate, tags=["meeting-rooms"])
async def create_meeting_room(data: MeetingRoomCreate,
                              db: DBSession,
                              admin: AdminUser):
    """Создает новую комнату."""
    return meeting_room_create(db, data)


@router.put("/meeting-rooms/{meeting_room_id}", response_model=MeetingRoomUpdate, tags=["meeting-rooms"])
async def update_meeting_room(meeting_room_id: str,
                              data: MeetingRoomUpdate,
                              db: DBSession,
                              admin: AdminUser):
    """Обновляет существующую комнату."""
    return meeting_room_update(db, meeting_room_id, data)


@router.delete("/meeting-rooms/{meeting_room_id}", tags=["meeting-rooms"])
async def delete_meeting_room(meeting_room_id: str,
                              db: DBSession,
                              admin: AdminUser):
    """Удаляет комнату."""
    return meeting_room_delete(db, meeting_room_id)

# __ Потом удалить __

@router.post("/make-admin/{user_id}", tags=["admin"])
async def make_admin(user_id: UUID, db: DBSession):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="Не найден")
    user.role = "admin"
    db.commit()
    return {"detail": "OK"}

# _______ Настройки _______

@router.post("/operating-hours", tags=["Settings - admin"])
async def set_operating_hours(db: DBSession,
                              data: OperatingHoursCreate,
                              admin: AdminUser):
    
    return set_hours(db, data)

@router.put("/operating-hours/{day_of_week}", tags=["Settings - admin"])
async def update_operating_hours(db: DBSession,
                                 day_of_week: int,
                                 data: OperatingHoursUpdate,
                                 admin: AdminUser):
    return update_hours(db, day_of_week, data)

# _______ Блокнутые слоты _______

@router.post("/blocked-slots", response_model=BlockedSlotResponse, tags=["Blocked-slots"])
async def create_blocked_slot(data: BlockedSlotCreate,
                              db: DBSession,
                              admin: AdminUser):
    return bs_create(db, data, admin_id=admin.id)


@router.delete("/blocked-slots/{blocked_slot_id}", tags=["Blocked-slots"])
async def delete_blocked_slot(slot_id: UUID,
                              db: DBSession,
                              admin: AdminUser):
    return bs_delete(db, slot_id)

# _______ Аналитика _______

@router.get("/analytics/occupancy", tags=["Analytics"])
async def get_analytics_occupancy(db: DBSession,
                                  admin: AdminUser):
    return get_occupancy(db)

@router.get("/analytics/popular", tags=["Analytics"])
async def get_analytics_popular(db: DBSession,
                               admin: AdminUser):
    return get_popular(db)

@router.get("/analytics/revenue", tags=["Analytics"])
async def get_analytics_revenue(db: DBSession,
                               admin: AdminUser,
                               date_from: datetime = None,
                               date_to: datetime = None):
    if not date_from:
        date_from = datetime.now(timezone.utc).replace(day=1)
    if not date_to:
        date_to = datetime.now(timezone.utc)
    return get_revenue(db, date_from, date_to)

@router.get("/analytics/daily-report", tags=["Analytics"])
async def get_analytics_daily_report(db: DBSession,
                                     admin: AdminUser):
    return get_daily_report(db)