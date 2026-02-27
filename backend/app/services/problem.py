from typing import Optional, List
from sqlalchemy.orm import Session
from app.models.problem import Problem
from app.schemas.problem import ProblemCreate, ProblemUpdate
from app.models.user import User


def get_problem(db: Session, problem_id: str) -> Optional[Problem]:
    """Get problem by ID"""
    return db.query(Problem).filter(Problem.id == problem_id).first()


def get_problems(
    db: Session, 
    skip: int = 0, 
    limit: int = 100,
    difficulty: Optional[str] = None
) -> List[Problem]:
    """Get all problems with optional filtering"""
    query = db.query(Problem).filter(Problem.is_active == True)
    
    if difficulty:
        query = query.filter(Problem.difficulty == difficulty)
    
    return query.offset(skip).limit(limit).all()


def create_problem(
    db: Session, 
    problem: ProblemCreate, 
    user: User
) -> Problem:
    """Create a new problem"""
    db_problem = Problem(
        title=problem.title,
        description=problem.description,
        difficulty=problem.difficulty,
        time_limit=problem.time_limit,
        memory_limit=problem.memory_limit,
        created_by=user.id
    )
    db.add(db_problem)
    db.commit()
    db.refresh(db_problem)
    return db_problem


def update_problem(
    db: Session, 
    problem_id: str, 
    problem_update: ProblemUpdate
) -> Optional[Problem]:
    """Update problem"""
    db_problem = get_problem(db, problem_id)
    if not db_problem:
        return None
    
    update_data = problem_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(db_problem, field, value)
    
    db.add(db_problem)
    db.commit()
    db.refresh(db_problem)
    return db_problem


def delete_problem(db: Session, problem_id: str) -> bool:
    """Delete problem (soft delete)"""
    db_problem = get_problem(db, problem_id)
    if not db_problem:
        return False
    
    db_problem.is_active = False
    db.commit()
    return True