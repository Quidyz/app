from fastapi import HTTPException
from sqlalchemy.orm import Session
from models.users import User
from schemas.user import UserCreate, UserUpdate
from core.security import get_password_hash, verify_password


def create_user(db: Session, data: UserCreate) -> User:
    """Создает нового пользователя в базе данных."""
    
    # Проверяем, существует ли уже пользователь с таким email
    mail_exists = db.query(User).filter(User.email == data.email).first()
    if mail_exists:
        raise HTTPException(status_code=400, detail="Пользователь с таким email уже существует")
    
    # Хэшируем пароль перед сохранением
    hashed_password = get_password_hash(data.password)
    
    db_user = User(
        email=data.email,
        hashed_password=hashed_password,
        full_name=data.full_name,
        phone=data.phone
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def update_user(db: Session, user_id: str, data: UserUpdate) -> User:
    """Обновляет информацию о пользователе."""
    db_user = db.query(User).filter(User.id == user_id).first()
    if not db_user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    if data.full_name is not None:
        db_user.full_name = data.full_name
    if data.phone is not None:
        db_user.phone = data.phone
    
    db.commit()
    db.refresh(db_user)
    return db_user


def authenticate_user(db: Session, email: str, password: str) -> User | None:
    # Инициализируем пользователя по email
    user = db.query(User).filter(User.email == email).first()
    if not user:
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user