from typing import Any
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPBearer
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.user import UserCreate, User as UserSchema
from app.models.user import User as UserModel
from app.services.user import create_user, authenticate_user
from app.core.security import create_access_token
from app.core.deps import get_current_user

router = APIRouter()
security = HTTPBearer()


@router.post("/register", response_model=UserSchema)
def register_user(
    user: UserCreate,
    db: Session = Depends(get_db)
) -> Any:
    """Register a new user"""
    # Check if user already exists
    existing_user = db.query(UserModel).filter(
        (UserModel.email == user.email) | (UserModel.username == user.username)
    ).first()
    
    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email or username already registered"
        )
    
    return create_user(db, user)


@router.post("/login")
def login_user(
    username: str,
    password: str,
    db: Session = Depends(get_db)
):
    """Login user and return JWT token"""
    user = authenticate_user(db, username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token = create_access_token(data={"sub": str(user.id)})
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(user.id),
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name
        }
    }


@router.get("/me", response_model=UserSchema)
def read_current_user(
    current_user: UserSchema = Depends(get_current_user)
) -> Any:
    """Get current user information"""
    return current_user