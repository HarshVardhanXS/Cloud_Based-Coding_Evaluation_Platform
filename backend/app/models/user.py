from sqlalchemy import Column, String, Boolean, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from app.db.base import Base
import uuid


class User(Base):
    """User model for the coding platform"""
    
    __tablename__ = "users"
    
    # Primary key with UUID
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        index=True,
        server_default=text("gen_random_uuid()")
    )
    
    # User credentials
    email = Column(
        String(255),
        unique=True,
        index=True,
        nullable=False
    )
    
    username = Column(
        String(50),
        unique=True,
        index=True,
        nullable=False
    )
    
    hashed_password = Column(
        String(255),
        nullable=False
    )
    
    # User profile
    full_name = Column(
        String(100),
        nullable=True
    )
    
    is_active = Column(
        Boolean,
        default=True,
        nullable=False
    )
    
    is_superuser = Column(
        Boolean,
        default=False,
        nullable=False
    )
    
    # Timestamps
    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
    
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )
    
    def __repr__(self):
        return f"<User(id={self.id}, username='{self.username}', email='{self.email}')>"