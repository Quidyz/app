from uuid import UUID
from datetime import datetime
from pydantic import BaseModel, EmailStr


# ______ Пользователь ______

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    phone: str | None = None


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    full_name: str | None = None
    phone: str | None = None


class UserResponse(UserBase):
    id: UUID
    role: str
    created_at: datetime
    is_active: bool
    
    model_config = {
        "from_attributes": True
    }
        
# ______ Авторизация ______
        
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    
    
class TokenData(BaseModel):
    user_id: UUID | None = None