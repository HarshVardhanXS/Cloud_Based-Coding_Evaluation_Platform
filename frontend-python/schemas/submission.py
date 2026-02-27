from pydantic import BaseModel, Field, validator
from typing import Optional, List
from datetime import datetime
from enum import Enum
import re


class SubmissionStatus(str, Enum):
    """Submission status enum"""
    PENDING = "pending"
    RUNNING = "running"
    ACCEPTED = "accepted"
    WRONG_ANSWER = "wrong_answer"
    TIME_LIMIT_EXCEEDED = "time_limit_exceeded"
    RUNTIME_ERROR = "runtime_error"
    COMPILATION_ERROR = "compilation_error"
    MEMORY_LIMIT_EXCEEDED = "memory_limit_exceeded"


class SubmissionBase(BaseModel):
    """Base submission schema"""
    user_id: str = Field(..., description="User ID")
    problem_id: str = Field(..., description="Problem ID")
    code: str = Field(..., min_length=1, max_length=50000, description="User code")
    language: str = Field("python", description="Programming language")
    
    @validator('user_id', 'problem_id')
    def validate_uuid(cls, v):
        """Validate UUID format"""
        if not re.match(r'^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$', v):
            raise ValueError('Invalid UUID format')
        return v
    
    @validator('language')
    def validate_language(cls, v):
        """Validate supported languages"""
        supported_languages = ['python', 'javascript', 'java', 'c++', 'c']
        if v.lower() not in supported_languages:
            raise ValueError(f"Language must be one of: {', '.join(supported_languages)}")
        return v.lower()
    
    @validator('code')
    def validate_code(cls, v):
        """Validate code content"""
        if not v or not v.strip():
            raise ValueError("Code cannot be empty")
        
        # Basic security check - prevent dangerous imports
        dangerous_patterns = [
            r'import\s+os', r'import\s+sys', r'import\s+subprocess',
            r'import\s+shutil', r'import\s+socket', r'import\s+urllib',
            r'exec\(', r'eval\(', r'__import__'
        ]
        
        for pattern in dangerous_patterns:
            if re.search(pattern, v, re.IGNORECASE):
                raise ValueError("Code contains potentially dangerous operations")
        
        return v.strip()


class SubmissionCreate(SubmissionBase):
    """Schema for submission creation"""
    pass


class SubmissionUpdate(BaseModel):
    """Schema for submission updates"""
    status: Optional[SubmissionStatus] = None
    execution_time: Optional[int] = None
    memory_used: Optional[int] = None
    error_message: Optional[str] = None
    passed_test_cases: Optional[int] = None
    total_test_cases: Optional[int] = None


class Submission(SubmissionBase):
    """Schema for submission response"""
    id: str
    status: SubmissionStatus
    execution_time: Optional[int] = None
    memory_used: Optional[int] = None
    error_message: Optional[str] = None
    passed_test_cases: int
    total_test_cases: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class SubmissionResult(BaseModel):
    """Schema for submission result"""
    submission_id: str
    status: SubmissionStatus
    execution_time: Optional[int] = None
    memory_used: Optional[int] = None
    error_message: Optional[str] = None
    passed_test_cases: int
    total_test_cases: int
    test_results: List[dict] = []
