from sqlalchemy import Column, Text, String, Integer, DateTime, text, ForeignKey
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base
import uuid


class SubmissionStatus:
    """Submission status enum"""
    PENDING = "pending"
    RUNNING = "running"
    ACCEPTED = "accepted"
    WRONG_ANSWER = "wrong_answer"
    TIME_LIMIT_EXCEEDED = "time_limit_exceeded"
    RUNTIME_ERROR = "runtime_error"
    COMPILATION_ERROR = "compilation_error"
    MEMORY_LIMIT_EXCEEDED = "memory_limit_exceeded"


class Submission(Base):
    """Submission model for user code attempts"""
    
    __tablename__ = "submissions"
    
    # Primary key with UUID
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        index=True,
        server_default=text("gen_random_uuid()")
    )
    
    # Submission data
    user_id = Column(
        UUID(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False
    )
    
    problem_id = Column(
        UUID(as_uuid=True),
        ForeignKey("problems.id", ondelete="CASCADE"),
        nullable=False
    )
    
    code = Column(
        Text,
        nullable=False
    )
    
    language = Column(
        String(50),
        default="python",
        nullable=False
    )
    
    # Execution results
    status = Column(
        String(30),
        default=SubmissionStatus.PENDING,
        nullable=False
    )
    
    execution_time = Column(
        Integer,  # in milliseconds
        nullable=True
    )
    
    memory_used = Column(
        Integer,  # in KB
        nullable=True
    )
    
    error_message = Column(
        Text,
        nullable=True
    )
    
    # Test case results
    passed_test_cases = Column(
        Integer,
        default=0,
        nullable=False
    )
    
    total_test_cases = Column(
        Integer,
        default=0,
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
    user = relationship(
        "User",
        back_populates="submissions"
    )
    
    problem = relationship(
        "Problem",
        back_populates="submissions"
    )
    
    def __repr__(self):
        return f"<Submission(id={self.id}, user_id={self.user_id}, problem_id={self.problem_id}, status='{self.status}')>"