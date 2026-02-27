#!/usr/bin/env python3
import os
import sys
import json
import subprocess
import signal
import time
import tempfile
from typing import Dict, List, Any


class TimeoutError(Exception):
    pass


class CodeRunner:
    def __init__(self, timeout: int = 5):
        self.timeout = timeout
        self.results = {
            "status": "accepted",
            "execution_time": 0,
            "memory_used": 0,
            "error_message": None,
            "passed_test_cases": 0,
            "total_test_cases": 0,
            "test_results": []
        }
    
    def timeout_handler(self, signum, frame):
        raise TimeoutError("Execution timed out")
    
    def run_code(self, code_file: str, test_cases: List[Dict]) -> Dict[str, Any]:
        """Run user code against test cases"""
        self.results["total_test_cases"] = len(test_cases)
        
        for i, test_case in enumerate(test_cases):
            test_result = self.run_single_test(code_file, test_case, i)
            self.results["test_results"].append(test_result)
            
            if test_result["status"] != "passed":
                self.results["status"] = test_result["status"]
                self.results["error_message"] = test_result.get("error_message")
                break
            else:
                self.results["passed_test_cases"] += 1
        
        return self.results
    
    def run_single_test(self, code_file: str, test_case: Dict, test_index: int) -> Dict[str, Any]:
        """Run code against a single test case"""
        test_result = {
            "test_index": test_index,
            "status": "passed",
            "execution_time": 0,
            "memory_used": 0,
            "input": test_case["input"],
            "expected_output": test_case["expected_output"],
            "actual_output": None,
            "error_message": None
        }
        
        # Set up input/output
        input_data = test_case["input"].strip()
        expected_output = test_case["expected_output"].strip()
        
        try:
            # Set up timeout
            signal.signal(signal.SIGALRM, self.timeout_handler)
            signal.alarm(self.timeout)
            
            start_time = time.time()
            
            # Run the code
            process = subprocess.run(
                ["python3", code_file],
                input=input_data,
                text=True,
                capture_output=True,
                timeout=self.timeout,
                cwd="/app"
            )
            
            end_time = time.time()
            execution_time = int((end_time - start_time) * 1000)  # Convert to milliseconds
            
            # Cancel timeout
            signal.alarm(0)
            
            # Check execution result
            if process.returncode != 0:
                test_result["status"] = "runtime_error"
                test_result["error_message"] = process.stderr.strip()
                return test_result
            
            # Get output
            actual_output = process.stdout.strip()
            test_result["actual_output"] = actual_output
            test_result["execution_time"] = execution_time
            
            # Compare output
            if actual_output != expected_output:
                test_result["status"] = "wrong_answer"
                test_result["error_message"] = f"Expected: {expected_output}, Got: {actual_output}"
            
        except TimeoutError:
            test_result["status"] = "time_limit_exceeded"
            test_result["error_message"] = f"Code execution exceeded {self.timeout} seconds"
            signal.alarm(0)  # Cancel timeout
            
        except subprocess.TimeoutExpired:
            test_result["status"] = "time_limit_exceeded"
            test_result["error_message"] = f"Code execution exceeded {self.timeout} seconds"
            
        except Exception as e:
            test_result["status"] = "runtime_error"
            test_result["error_message"] = str(e)
            signal.alarm(0)  # Cancel timeout
        
        return test_result


def main():
    """Main execution function"""
    try:
        # Check if required files exist
        if not os.path.exists("solution.py"):
            print(json.dumps({
                "status": "compilation_error",
                "error_message": "No solution.py file found"
            }))
            return
        
        if not os.path.exists("test_cases.json"):
            print(json.dumps({
                "status": "compilation_error", 
                "error_message": "No test_cases.json file found"
            }))
            return
        
        # Read test cases
        with open("test_cases.json", "r") as f:
            test_cases = json.load(f)
        
        # Run code
        runner = CodeRunner(timeout=5)  # 5 second timeout
        results = runner.run_code("solution.py", test_cases)
        
        # Print results as JSON (last line of output)
        print(json.dumps(results))
        
    except Exception as e:
        # Print error as JSON
        print(json.dumps({
            "status": "runtime_error",
            "error_message": f"Runner error: {str(e)}"
        }))


if __name__ == "__main__":
    main()