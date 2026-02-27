from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.submission import Submission, SubmissionCreate, SubmissionResult
from app.models.user import User
from app.models.problem import Problem
from app.services.submission import (
    get_submission, get_submissions_by_user, get_submissions_by_problem,
    create_submission, update_submission_status, get_user_problem_submissions
)
from app.core.deps import get_current_user
from app.worker.tasks import execute_submission

router = APIRouter()


@router.post("/", response_model=Submission)
def submit_code(
    submission: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Submit code for execution"""
    # Get problem
    problem = db.query(Problem).filter(Problem.id == submission.problem_id).first()
    if not problem:
        raise HTTPException(
            status_code=404,
            detail="Problem not found"
        )
    
    # Create submission
    db_submission = create_submission(db, submission, current_user, problem)
    
    # Queue execution task
    execute_submission.delay(str(db_submission.id))
    
    return db_submission


@router.get("/user", response_model=List[Submission])
def get_user_submissions(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get current user's submissions"""
    return get_submissions_by_user(db, str(current_user.id), skip=skip, limit=limit)


@router.get("/user/{problem_id}", response_model=List[Submission])
def get_user_problem_submissions(
    problem_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get current user's submissions for a specific problem"""
    return get_user_problem_submissions(db, str(current_user.id), problem_id)


@router.get("/{submission_id}", response_model=Submission)
def get_submission_result(
    submission_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get submission result"""
    submission = get_submission(db, submission_id)
    if not submission:
        raise HTTPException(
            status_code=404,
            detail="Submission not found"
        )
    
    # Only allow submission owner or superuser to view
    if submission.user_id != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    
    return submission


@router.get("/problem/{problem_id}", response_model=List[Submission])
def get_problem_submissions(
    problem_id: str,
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get all submissions for a problem"""
    return get_submissions_by_problem(db, problem_id, skip=skip, limit=limit)