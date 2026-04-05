from typing import Annotated
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from core.database import get_db
from core.security import decode_access_token
from models.users import User


oauth_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")
DBSession = Annotated[Session, Depends(get_db)]



def get_current_user(db: DBSession,
                     token: str  = Depends(oauth_scheme)
                     ) -> User:
    user_id = decode_access_token(token)
    user = db.query(User).filter(User.id == user_id["user_id"]).first()
    
    if not user:
        raise HTTPException(status_code=401, detail="Пользователь не найден")
    
    if not user.is_active:
        raise HTTPException(status_code=403, detail="Пользователь не активен")
   
    return user


def requires_admin(current_user: User = Depends(get_current_user)):
    
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Недостаточно прав")
    
    return current_user

CurrentUser = Annotated[User, Depends(get_current_user)]
AdminUser = Annotated[User, Depends(requires_admin)]