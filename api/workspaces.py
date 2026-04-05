from fastapi import APIRouter
from schemas.workspace import WorkspaceResponse
from services.wokrspace_service import (
    get_workspace as ws_get,
    get_workspaces as ws_get_all
)
from core.dependencies import DBSession
from services.availability_service import get_available_status
from datetime import date


router = APIRouter(prefix="/workspaces", tags=["workspaces"])


@router.get("/", response_model=list[WorkspaceResponse])
async def get_workspaces(db: DBSession):
    return ws_get_all(db)


@router.get("/{workspace_id}/availability")
async def get_workspace_availability(workspace_id: str, date: date, db: DBSession):
    return get_available_status(db, date, workspace_id=workspace_id)


@router.get("/{workspace_id}", response_model=WorkspaceResponse)
async def get_workspace(workspace_id: str,
                        db: DBSession):
    return ws_get(db, workspace_id)