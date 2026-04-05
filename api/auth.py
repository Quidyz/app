from fastapi import APIRouter, Depends, HTTPException
from services.user_service import create_user, authenticate_user
from schemas.user import UserCreate, UserResponse, UserUpdate, Token
from models.users import User
from core.security import create_access_token
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from core.dependencies import get_current_user, DBSession


router = APIRouter(prefix="/auth", tags=["auth"])
oauth_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@router.post("/register", response_model=UserResponse, status_code=201)
async def register_user(data: UserCreate, db: DBSession):
    return create_user(db, data)


@router.post("/login", response_model=Token)
async def login_user(db: DBSession, data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(db, data.username, data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Неверные учетные данные")
    access_token = create_access_token({"user_id": str(user.id)})
    return Token(access_token=access_token)


@router.get("/me", response_model=UserResponse)
async def get_user(current_user: User = Depends(get_current_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_user(data: UserUpdate,
                      db: DBSession,
                      current_user: User = Depends(get_current_user)):
    return update_user(db, current_user.id, data)