from sqlalchemy import Column, String, Text, Integer, DateTime, text, ForeignKey, Boolean, Index
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base
import uuid


class Problem(Base):
    """Problem model for coding challenges"""
    
    __tablename__ = "problems"
    
    # Primary key with UUID
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        index=True,
        server_default=text("gen_random_uuid()")
    )
    
    # Problem details
    title = Column(
        String(200),
        index=True,
        nullable=False
    )
    
    description = Column(
        Text,
        nullable=False
    )
    
    difficulty = Column(
        String(20),
        index=True,
        nullable=False
    )
    
    # Constraints
    time_limit = Column(
        Integer,  # in milliseconds
        default=2000,
        nullable=False
    )
    
    memory_limit = Column(
        Integer,  # in MB
        default=256,
        nullable=False
    )
    
    # Metadata
    created_by = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    
    is_active = Column(
        Boolean,
        default=True,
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
    
    # Relationships
    test_cases = relationship(
        "TestCase",
        back_populates="problem",
        cascade="all, delete-orphan"
    )
    
    submissions = relationship(
        "Submission",
        back_populates="problem"
    )
    
    def __repr__(self):
        return f"<Problem(id={self.id}, title='{self.title}', difficulty='{self.difficulty}')>"