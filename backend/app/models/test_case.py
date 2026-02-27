from sqlalchemy import Column, Text, Integer, DateTime, text, ForeignKey, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.db.base import Base
import uuid


class TestCase(Base):
    """Test case model for problem validation"""
    
    __tablename__ = "test_cases"
    
    # Primary key with UUID
    id = Column(
        UUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        unique=True,
        index=True,
        server_default=text("gen_random_uuid()")
    )
    
    # Test case data
    problem_id = Column(
        UUID(as_uuid=True),
        ForeignKey("problems.id", ondelete="CASCADE"),
        nullable=False
    )
    
    input_data = Column(
        Text,
        nullable=False
    )
    
    expected_output = Column(
        Text,
        nullable=False
    )
    
    # Test case metadata
    is_hidden = Column(
        Boolean,
        default=False,
        nullable=False
    )
    
    order = Column(
        Integer,
        default=1,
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
    problem = relationship(
        "Problem",
        back_populates="test_cases"
    )
    
    def __repr__(self):
        return f"<TestCase(id={self.id}, problem_id={self.problem_id}, order={self.order})>"