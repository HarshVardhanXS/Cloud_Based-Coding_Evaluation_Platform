from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.problem import Problem, ProblemCreate, ProblemUpdate
from app.models.problem import Problem as ProblemModel
from app.models.user import User
from app.services.problem import (
    get_problem, get_problems, create_problem, 
    update_problem, delete_problem
)
from app.core.deps import get_current_user, get_current_superuser

router = APIRouter()


@router.get("/", response_model=List[Problem])
def read_problems(
    db: Session = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    difficulty: str = None,
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get all problems"""
    return get_problems(db, skip=skip, limit=limit, difficulty=difficulty)


@router.get("/{problem_id}", response_model=Problem)
def read_problem(
    problem_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Get problem by ID"""
    problem = get_problem(db, problem_id)
    if not problem:
        raise HTTPException(
            status_code=404,
            detail="Problem not found"
        )
    return problem


@router.post("/", response_model=Problem)
def create_new_problem(
    problem: ProblemCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Create a new problem"""
    return create_problem(db, problem, current_user)


@router.put("/{problem_id}", response_model=Problem)
def update_existing_problem(
    problem_id: str,
    problem_update: ProblemUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Update a problem"""
    problem = get_problem(db, problem_id)
    if not problem:
        raise HTTPException(
            status_code=404,
            detail="Problem not found"
        )
    
    # Only allow problem creator or superuser to update
    if problem.created_by != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    
    return update_problem(db, problem_id, problem_update)


@router.delete("/{problem_id}")
def delete_problem_endpoint(
    problem_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> Any:
    """Delete a problem (soft delete)"""
    problem = get_problem(db, problem_id)
    if not problem:
        raise HTTPException(
            status_code=404,
            detail="Problem not found"
        )
    
    # Only allow problem creator or superuser to delete
    if problem.created_by != current_user.id and not current_user.is_superuser:
        raise HTTPException(
            status_code=403,
            detail="Not enough permissions"
        )
    
    delete_problem(db, problem_id)
    return {"message": "Problem deleted successfully"}