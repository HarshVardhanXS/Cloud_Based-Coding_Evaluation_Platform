from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
import re


class ProblemBase(BaseModel):
    """Base problem schema"""
    title: str = Field(..., min_length=5, max_length=200, description="Problem title")
    description: str = Field(..., min_length=10, max_length=10000, description="Problem description")
    difficulty: str = Field(..., description="Problem difficulty level")
    time_limit: int = Field(2000, ge=100, le=30000, description="Time limit in milliseconds")
    memory_limit: int = Field(256, ge=64, le=1024, description="Memory limit in MB")
    
    @validator('difficulty')
    def validate_difficulty(cls, v):
        """Validate difficulty level"""
        valid_difficulties = ['easy', 'medium', 'hard']
        if v.lower() not in valid_difficulties:
            raise ValueError(f"Difficulty must be one of: {', '.join(valid_difficulties)}")
        return v.lower()
    
    @validator('title')
    def validate_title(cls, v):
        """Validate title format"""
        if not re.match(r'^[a-zA-Z0-9\s\-_]+$', v):
            raise ValueError("Title can only contain letters, numbers, spaces, hyphens, and underscores")
        return v.strip()


class ProblemCreate(ProblemBase):
    """Schema for problem creation"""
    pass


class ProblemUpdate(BaseModel):
    """Schema for problem updates"""
    title: Optional[str] = None
    description: Optional[str] = None
    difficulty: Optional[str] = None
    time_limit: Optional[int] = None
    memory_limit: Optional[int] = None
    is_active: Optional[bool] = None


class Problem(ProblemBase):
    """Schema for problem response"""
    id: str
    created_by: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ProblemInDB(Problem):
    """Schema for problem in database"""
    pass
