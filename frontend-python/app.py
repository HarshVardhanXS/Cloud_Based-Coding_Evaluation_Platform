from fastapi import FastAPI, Request, Depends, HTTPException, Form, Response
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from datetime import datetime, timedelta
from typing import Optional
import httpx
import os
import sys

# use local schemas package for frontend
from schemas.user import UserCreate
from schemas.problem import Problem
from schemas.submission import SubmissionCreate

app = FastAPI(title="Cloud Code Platform - Python Frontend")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Setup static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Security
security = HTTPBearer(auto_error=False)

# Configuration
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000/api/v1")
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key")

async def get_current_user(token: Optional[HTTPAuthorizationCredentials] = Depends(security)):
    """Get current user from JWT token"""
    if not token:
        return None
    
    try:
        payload = jwt.decode(token.credentials, SECRET_KEY, algorithms=["HS256"])
        username: str = payload.get("sub")
        if username is None:
            return None
        return {"username": username}
    except JWTError:
        return None

@app.get("/", response_class=HTMLResponse)
async def home(request: Request, user = Depends(get_current_user)):
    """Home page"""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "user": user
    })

@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    """Login page"""
    return templates.TemplateResponse("auth/login.html", {"request": request})

@app.get("/register", response_class=HTMLResponse)
async def register_page(request: Request):
    """Register page"""
    return templates.TemplateResponse("auth/register.html", {"request": request})

@app.get("/problems", response_class=HTMLResponse)
async def problems_page(request: Request, user = Depends(get_current_user)):
    """Problems list page"""
    if not user:
        return RedirectResponse(url="/login")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_BASE_URL}/problems")
        problems = response.json() if response.status_code == 200 else []
    
    return templates.TemplateResponse("problems/list.html", {
        "request": request,
        "user": user,
        "problems": problems
    })

@app.get("/problems/{problem_id}", response_class=HTMLResponse)
async def problem_detail_page(request: Request, problem_id: int, user = Depends(get_current_user)):
    """Problem detail page"""
    if not user:
        return RedirectResponse(url="/login")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_BASE_URL}/problems/{problem_id}")
        if response.status_code != 200:
            raise HTTPException(status_code=404, detail="Problem not found")
        
        problem = response.json()
    
    return templates.TemplateResponse("problems/detail.html", {
        "request": request,
        "user": user,
        "problem": problem
    })

@app.get("/editor/{problem_id}", response_class=HTMLResponse)
async def code_editor_page(request: Request, problem_id: int, user = Depends(get_current_user)):
    """Code editor page"""
    if not user:
        return RedirectResponse(url="/login")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_BASE_URL}/problems/{problem_id}")
        if response.status_code != 200:
            raise HTTPException(status_code=404, detail="Problem not found")
        
        problem = response.json()
    
    return templates.TemplateResponse("editor/index.html", {
        "request": request,
        "user": user,
        "problem": problem
    })

@app.get("/submissions", response_class=HTMLResponse)
async def submissions_page(request: Request, user = Depends(get_current_user)):
    """Submissions history page"""
    if not user:
        return RedirectResponse(url="/login")
    
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{API_BASE_URL}/submissions/user", headers={
            "Authorization": f"Bearer {request.cookies.get('access_token')}"
        })
        submissions = response.json() if response.status_code == 200 else []
    
    return templates.TemplateResponse("submissions/list.html", {
        "request": request,
        "user": user,
        "submissions": submissions
    })

@app.post("/auth/login")
async def login(
    request: Request,
    username: str = Form(...),
    password: str = Form(...)
):
    """Handle login form submission"""
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{API_BASE_URL}/auth/login", data={
            "username": username,
            "password": password
        })
        
        if response.status_code == 200:
            token = response.json()["access_token"]
            redirect_response = RedirectResponse(url="/problems", status_code=302)
            redirect_response.set_cookie(
                key="access_token",
                value=token,
                httponly=True,
                max_age=1800,  # 30 minutes
                secure=False  # Set to True in production with HTTPS
            )
            return redirect_response
        else:
            return templates.TemplateResponse("auth/login.html", {
                "request": request,
                "error": "Invalid credentials"
            })

@app.post("/auth/register")
async def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    password_confirm: str = Form(...)
):
    """Handle register form submission"""
    if password != password_confirm:
        return templates.TemplateResponse("auth/register.html", {
            "request": request,
            "error": "Passwords do not match"
        })
    
    user_data = UserCreate(username=username, email=email, password=password)
    
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{API_BASE_URL}/auth/register", json=user_data.dict())
        
        if response.status_code == 200:
            return RedirectResponse(url="/login", status_code=302)
        else:
            return templates.TemplateResponse("auth/register.html", {
                "request": request,
                "error": response.json().get("detail", "Registration failed")
            })

@app.post("/submissions")
async def submit_code(
    request: Request,
    problem_id: int = Form(...),
    code: str = Form(...),
    language: str = Form(...)
):
    """Handle code submission"""
    user = await get_current_user(HTTPAuthorizationCredentials(
        credentials=request.cookies.get("access_token")
    ))
    
    if not user:
        return RedirectResponse(url="/login")
    
    submission_data = SubmissionCreate(
        problem_id=problem_id,
        code=code,
        language=language
    )
    
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{API_BASE_URL}/submissions",
            json=submission_data.dict(),
            headers={"Authorization": f"Bearer {request.cookies.get('access_token')}"}
        )
        
        if response.status_code == 200:
            return RedirectResponse(url=f"/submissions", status_code=302)
        else:
            # Get problem details for error page
            problem_response = await client.get(f"{API_BASE_URL}/problems/{problem_id}")
            problem = problem_response.json() if problem_response.status_code == 200 else None
            
            return templates.TemplateResponse("editor/index.html", {
                "request": request,
                "user": user,
                "problem": problem,
                "code": code,
                "language": language,
                "error": response.json().get("detail", "Submission failed")
            })

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)