import os
import subprocess
import tempfile
import json
from celery import shared_task
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from app.core.config import settings
from app.models.submission import Submission, SubmissionStatus
from app.models.test_case import TestCase
from app.db.session import AsyncSessionLocal
from app.services.submission import update_submission_status


@shared_task
def execute_submission(submission_id: str):
    """Execute a submission in a Docker container"""
    try:
        # Get submission and related data
        engine = create_engine(settings.DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        try:
            submission = db.query(Submission).filter(Submission.id == submission_id).first()
            if not submission:
                return {"error": "Submission not found"}
            
            # Update status to running
            update_submission_status(
                db, submission_id, SubmissionStatus.RUNNING
            )
            
            # Get test cases for this problem
            test_cases = db.query(TestCase).filter(
                TestCase.problem_id == submission.problem_id
            ).order_by(TestCase.order).all()
            
            if not test_cases:
                update_submission_status(
                    db, submission_id, SubmissionStatus.COMPILATION_ERROR,
                    error_message="No test cases found for this problem"
                )
                return {"error": "No test cases found"}
            
            # Prepare execution
            submission.total_test_cases = len(test_cases)
            db.commit()
            
            # Execute in Docker
            result = execute_in_docker(submission, test_cases)
            
            # Update submission with results
            update_submission_status(
                db, submission_id,
                status=result["status"],
                execution_time=result.get("execution_time"),
                memory_used=result.get("memory_used"),
                error_message=result.get("error_message"),
                passed_test_cases=result.get("passed_test_cases", 0),
                total_test_cases=result.get("total_test_cases", len(test_cases))
            )
            
            return result
            
        finally:
            db.close()
            
    except Exception as e:
        # Update with error status
        engine = create_engine(settings.DATABASE_URL)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
        db = SessionLocal()
        
        try:
            update_submission_status(
                db, submission_id, SubmissionStatus.RUNTIME_ERROR,
                error_message=str(e)
            )
        finally:
            db.close()
        
        return {"error": str(e)}


def execute_in_docker(submission: Submission, test_cases: list) -> dict:
    """Execute code in Docker container with enhanced security"""
    with tempfile.TemporaryDirectory() as temp_dir:
        # Write user code to file with validation
        code_file = os.path.join(temp_dir, "solution.py")
        sanitized_code = sanitize_user_code(submission.code)
        with open(code_file, "w") as f:
            f.write(sanitized_code)
        
        # Prepare test cases
        test_data = []
        for i, test_case in enumerate(test_cases):
            test_data.append({
                "input": test_case.input_data,
                "expected_output": test_case.expected_output
            })
        
        test_file = os.path.join(temp_dir, "test_cases.json")
        with open(test_file, "w") as f:
            json.dump(test_data, f)
        
        # Run Docker container with enhanced security
        try:
            result = subprocess.run([
                "docker", "run", "--rm",
                "--memory", settings.EXECUTION_MEMORY_LIMIT,
                "--cpus", str(settings.EXECUTION_CPU_LIMIT),
                "--network", "none",
                "--pids-limit", "50",  # Reduced from 100
                "--read-only",
                "--security-opt", "seccomp=/etc/seccomp-profile.json",
                "--security-opt", "no-new-privileges",
                "--user", "appuser",
                "--workdir", "/app",
                "-v", f"{temp_dir}:/app:rw",
                "code-execution-sandbox:latest",
                "python", "/app/runner.py"
            ], capture_output=True, text=True, timeout=settings.EXECUTION_TIMEOUT / 1000)
            
            if result.returncode == 0:
                # Parse results
                output_lines = result.stdout.strip().split('\n')
                last_line = output_lines[-1]
                
                try:
                    result_data = json.loads(last_line)
                    return result_data
                except json.JSONDecodeError:
                    return {
                        "status": SubmissionStatus.RUNTIME_ERROR,
                        "error_message": "Invalid execution result format"
                    }
            else:
                if "timeout" in result.stderr.lower():
                    return {"status": SubmissionStatus.TIME_LIMIT_EXCEEDED}
                else:
                    return {
                        "status": SubmissionStatus.RUNTIME_ERROR,
                        "error_message": result.stderr
                    }
                    
        except subprocess.TimeoutExpired:
            return {"status": SubmissionStatus.TIME_LIMIT_EXCEEDED}
        except Exception as e:
            return {
                "status": SubmissionStatus.RUNTIME_ERROR,
                "error_message": str(e)
            }