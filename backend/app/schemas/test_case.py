from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class TestCaseBase(BaseModel):
    """Base test case schema"""
    problem_id: str
    input_data: str
    expected_output: str
    is_hidden: bool = False
    order: int = 1


class TestCaseCreate(TestCaseBase):
    """Schema for test case creation"""
    pass


class TestCaseUpdate(BaseModel):
    """Schema for test case updates"""
    input_data: Optional[str] = None
    expected_output: Optional[str] = None
    is_hidden: Optional[bool] = None
    order: Optional[int] = None


class TestCase(TestCaseBase):
    """Schema for test case response"""
    id: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True