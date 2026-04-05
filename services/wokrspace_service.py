from fastapi import HTTPException
from sqlalchemy.orm import Session
from models.workspaces import Workspace
from schemas.workspace import WorkspaceCreate, WorkspaceUpdate
from core.cache import cache_get, cache_set, cache_delete
from schemas.workspace import WorkspaceResponse


CACHE_KEY = "workspace:list"


def get_workspaces(db: Session):
    """Получает список рабочих пространств для пользователя."""
    cached = cache_get(CACHE_KEY)
    if cached is not None:
        return cached

    workspaces = db.query(Workspace).filter(Workspace.is_available.is_(True)).all()
    data = [WorkspaceResponse.model_validate(w).model_dump(mode="json") for w in workspaces]
    cache_set(CACHE_KEY, data)
    return data


def get_workspace(db: Session, workspace_id: str):
    """Получает конкретное рабочее пространство по ID."""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Рабочее пространство не найдено")
    return workspace


def create_workspace(db: Session, data: WorkspaceCreate):
    """Создает новое рабочее пространство."""
    db_workspace = Workspace(
        number=data.number,
        type=data.type,
        price_per_hour=data.price_per_hour,
        floor=data.floor,
        amenities=data.amentities,
    )
    db.add(db_workspace)
    db.commit()
    cache_delete(CACHE_KEY)
    db.refresh(db_workspace)
    return db_workspace


def update_workspace(db: Session, workspace_id: str, data: WorkspaceUpdate):
    """Обновляет рабочее пространство."""
    workspace = db.query(Workspace).filter(Workspace.id == workspace_id).first()
    if not workspace:
        raise HTTPException(status_code=404, detail="Рабочее пространство не найдено")
    
    if data.number is not None:
        workspace.number = data.number
        
    if data.type is not None:
        workspace.type = data.type
    
    if data.price_per_hour is not None:
        workspace.price_per_hour = data.price_per_hour
        
    if data.amentities is not None:
        workspace.amentities = data.amentities
        
    if data.floor is not None:
        workspace.floor = data.floor

    if data.is_available is not None:
        workspace.is_available = data.is_available

    db.commit()
    db.refresh(workspace)
    return workspace

    
def delete_workspace(db: Session, workspace_id: str):
    """Удаляет рабочее пространство."""
    db.query(Workspace).filter(Workspace.id == workspace_id).delete()
    db.commit()
    return {"detail": "OK"}

# workspace - number, type, price_per_hour, amenities, floor, is_available

# meeting_room - name, capacity, price_per_hour, equipment, floor, is_available