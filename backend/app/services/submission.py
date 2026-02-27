from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.submission import Submission, SubmissionStatus
from app.schemas.submission import SubmissionCreate
from app.models.user import User
from app.models.problem import Problem


def get_submission(db: Session, submission_id: str) -> Optional[Submission]:
    """Get submission by ID"""
    return db.query(Submission).filter(Submission.id == submission_id).first()


def get_submissions_by_user(
    db: Session, 
    user_id: str, 
    skip: int = 0, 
    limit: int = 100
) -> List[Submission]:
    """Get all submissions by user"""
    return db.query(Submission)\
        .filter(Submission.user_id == user_id)\
        .order_by(Submission.created_at.desc())\
        .offset(skip).limit(limit).all()


def get_submissions_by_problem(
    db: Session, 
    problem_id: str, 
    skip: int = 0, 
    limit: int = 100
) -> List[Submission]:
    """Get all submissions for a problem"""
    return db.query(Submission)\
        .filter(Submission.problem_id == problem_id)\
        .order_by(Submission.created_at.desc())\
        .offset(skip).limit(limit).all()


def create_submission(
    db: Session, 
    submission: SubmissionCreate, 
    user: User,
    problem: Problem
) -> Submission:
    """Create a new submission"""
    db_submission = Submission(
        user_id=user.id,
        problem_id=problem.id,
        code=submission.code,
        language=submission.language,
        status=SubmissionStatus.PENDING,
        passed_test_cases=0,
        total_test_cases=0
    )
    db.add(db_submission)
    db.commit()
    db.refresh(db_submission)
    return db_submission


def update_submission_status(
    db: Session, 
    submission_id: str, 
    status: SubmissionStatus,
    execution_time: Optional[int] = None,
    memory_used: Optional[int] = None,
    error_message: Optional[str] = None,
    passed_test_cases: Optional[int] = None,
    total_test_cases: Optional[int] = None
) -> Optional[Submission]:
    """Update submission status and results"""
    db_submission = get_submission(db, submission_id)
    if not db_submission:
        return None
    
    update_data = {
        "status": status,
        "execution_time": execution_time,
        "memory_used": memory_used,
        "error_message": error_message,
        "passed_test_cases": passed_test_cases,
        "total_test_cases": total_test_cases
    }
    
    for field, value in update_data.items():
        if value is not None:
            setattr(db_submission, field, value)
    
    db.add(db_submission)
    db.commit()
    db.refresh(db_submission)
    return db_submission


def get_user_problem_submissions(
    db: Session, 
    user_id: str, 
    problem_id: str
) -> List[Submission]:
    """Get all submissions by a user for a specific problem"""
    return db.query(Submission)\
        .filter(
            Submission.user_id == user_id,
            Submission.problem_id == problem_id
        )\
        .order_by(Submission.created_at.desc())\
        .all()