# Architecture Documentation

Cloud-Based Coding Evaluation Platform - Complete Architecture Overview

## Table of Contents
1. [System Architecture](#system-architecture)
2. [Component Diagrams](#component-diagrams)
3. [Data Flow](#data-flow)
4. [Deployment Architecture](#deployment-architecture)
5. [Security Architecture](#security-architecture)
6. [Database Schema](#database-schema)

---

## System Architecture

### High-Level System Design

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                           CLIENT TIER                                       │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │                    Web Browser / Client                              │  │
│  │  • HTTP/HTTPS    • JavaScript    • WebSockets (future)              │  │
│  └──────────────────────────────────┬───────────────────────────────────┘  │
└─────────────────────────────────────┼──────────────────────────────────────┘
                                      │ HTTP/REST
                                      │
┌─────────────────────────────────────▼──────────────────────────────────────┐
│                      PRESENTATION TIER                                      │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │          Frontend Service (Port 8001)                               │  │
│  │          Python FastAPI + Jinja2                                    │  │
│  │                                                                       │  │
│  │  • Static HTML Serving  • Template Rendering  • Form Handling      │  │
│  │  • JWT Token Management • CORS Support                             │  │
│  └──────────────────────────────────┬──────────────────────────────────┘  │
└─────────────────────────────────────┼──────────────────────────────────────┘
                                      │ REST API Calls
                                      │
┌─────────────────────────────────────▼──────────────────────────────────────┐
│                    APPLICATION / API TIER                                   │
│                                                                              │
│  ┌──────────────────────────────────────────────────────────────────────┐  │
│  │          Backend API Service (Port 8000)                            │  │
│  │          FastAPI + Uvicorn + SQLAlchemy                             │  │
│  │                                                                       │  │
│  │  ┌────────────────────────────────────────────────────────────────┐ │  │
│  │  │  Route Layer                                                  │ │  │
│  │  │  • /auth (register, login, me)                               │ │  │
│  │  │  • /problems (list, detail, create, update)                 │ │  │
│  │  │  • /submissions (create, list, detail)                     │ │  │
│  │  └────────────────────────┬─────────────────────────────────────┘ │  │
│  │                           │                                         │  │
│  │  ┌────────────────────────▼─────────────────────────────────────┐ │  │
│  │  │  Service Layer                                              │ │  │
│  │  │  • AuthService       • ProblemService   • SubmissionService │ │  │
│  │  │  • UserService       • ValidationService                    │ │  │
│  │  └────────────────────────┬─────────────────────────────────────┘ │  │
│  │                           │                                         │  │
│  │  ┌────────────────────────▼─────────────────────────────────────┐ │  │
│  │  │  Data Access Layer (SQLAlchemy ORM)                         │ │  │
│  │  │  • Models (User, Problem, Submission, TestCase)             │ │  │
│  │  └────────────────────────┬─────────────────────────────────────┘ │  │
│  └────────────────────────────┼──────────────────────────────────────┘  │
└─────────────────────────────────┼──────────────────────────────────────────┘
                                  │ SQL Queries
                    ┌─────────────┼─────────────┐
                    │             │             │
        ┌───────────▼─────┐   ┌───▼──────────┐ │
        │  PostgreSQL DB  │   │  Redis Cache │ │
        │  (Port 5432)    │   │ (Port 6379)  │ │
        └─────────────────┘   └──────────────┘ │
                                                │
                        ┌───────────────────────┘
                        │ Message Queue
                        │
                    ┌───▼──────────────┐
                    │  Celery Workers  │
                    │  Task Processing │
                    └───────┬──────────┘
                            │
                    ┌───────▼──────────┐
                    │  Execution       │
                    │  Sandbox         │
                    │  (Docker)        │
                    └──────────────────┘
```

### Frontend Architecture

```
┌─────────────────────────────────────────────────────────────┐
│            Frontend FastAPI Application (8001)              │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  Routes Layer                                               │
│  ├─ GET  /                      → Home Page                │
│  ├─ GET  /register              → Register Form            │
│  ├─ POST /auth/register         → Register Handler        │
│  ├─ GET  /login                 → Login Form              │
│  ├─ POST /auth/login            → Login Handler           │
│  ├─ GET  /problems              → Problems List           │
│  ├─ GET  /problems/{id}         → Problem Detail          │
│  ├─ GET  /editor/{id}           → Code Editor             │
│  └─ GET  /submissions           → Submissions List        │
│                                                               │
│  Middleware Stack                                           │
│  ├─ CORS (Cross-Origin Resource Sharing)                  │
│  ├─ Session & Cookie Management                           │
│  ├─ Static File Serving                                    │
│  └─ Jinja2 Template Rendering                             │
│                                                               │
│  Template Organization                                      │
│  ├─ templates/auth/              (Login, Register)        │
│  ├─ templates/problems/          (List, Detail)           │
│  ├─ templates/editor/            (Code Editor)            │
│  ├─ templates/submissions/       (History, Results)       │
│  └─ static/                      (CSS, JS, Images)        │
│                                                               │
└─────────────────────────────────────────────────────────────┘
         │
         └─→ HTTP Requests to Backend API (http://localhost:8000/api/v1)
```

### Backend API Architecture

```
┌─────────────────────────────────────────────────────────────┐
│         Backend FastAPI Application (8000)                  │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  API Routes                                                 │
│  ├─ /api/v1/auth/                                          │
│  │  ├─ POST   /register     (UserCreate)                  │
│  │  ├─ POST   /login        (LoginRequest)                │
│  │  └─ GET    /me           (Current User)                │
│  │                                                           │
│  ├─ /api/v1/problems/                                      │
│  │  ├─ GET    /            (List all)                     │
│  │  ├─ POST   /            (Create)                       │
│  │  ├─ GET    /{id}        (Get detail)                   │
│  │  ├─ PUT    /{id}        (Update)                       │
│  │  ├─ DELETE /{id}        (Delete)                       │
│  │  └─ GET    /{id}/test-cases  (Test cases)             │
│  │                                                           │
│  └─ /api/v1/submissions/                                   │
│     ├─ GET    /            (User submissions)             │
│     ├─ POST   /            (Create/Submit)                │
│     ├─ GET    /{id}        (Get detail)                   │
│     └─ GET    /{id}/status (Check status)                │
│                                                               │
│  Middleware Stack                                           │
│  ├─ CORS Configuration                                     │
│  ├─ Authentication (JWT)                                   │
│  ├─ Request Logging                                        │
│  ├─ Error Handling                                         │
│  ├─ Rate Limiting (slowapi)                               │
│  └─ Exception Handlers                                     │
│                                                               │
│  Service Layer                                              │
│  ├─ UserService                                            │
│  │  └─ create, read, update, authenticate                │
│  ├─ ProblemService                                         │
│  │  └─ CRUD operations, fetch test cases                 │
│  ├─ SubmissionService                                      │
│  │  └─ create, list, update, get results                │
│  └─ SecurityService                                        │
│     └─ password hashing, JWT generation                   │
│                                                               │
│  Data Models (ORM)                                          │
│  ├─ User Model                                             │
│  ├─ Problem Model                                          │
│  ├─ Submission Model                                       │
│  └─ TestCase Model                                         │
│                                                               │
│  Schema Validation                                          │
│  ├─ UserCreate, User, UserLogin                            │
│  ├─ ProblemCreate, Problem, ProblemDetail                  │
│  ├─ SubmissionCreate, Submission, SubmissionResult         │
│  └─ TestCaseCreate, TestCase                              │
│                                                               │
│  Dependencies                                               │
│  ├─ get_db()          → SQLAlchemy Session                │
│  ├─ get_current_user() → JWT validation                   │
│  └─ get_current_admin() → Role-based access              │
│                                                               │
└─────────────────────────────────────────────────────────────┘
         │                                │
         │                                └─→ Redis (Celery Tasks)
         │
         └─→ PostgreSQL Database Connection
```

---

## Component Diagrams

### Request Flow - User Registration

```
┌─────────────┐
│   Client    │
│  (Browser)  │
└──────┬──────┘
       │ 1. Display /register
       │
       ├─→ GET /register
       │
┌──────▼──────────────────┐
│  Frontend (Port 8001)    │
│  Render register.html    │
└──────┬──────────────────┘
       │ 2. User fills form & submits
       │
       ├─→ POST /auth/register
       │   (email, username, password)
       │
┌──────▼──────────────────┐
│  Backend (Port 8000)     │
│  /api/v1/auth/register  │
│                          │
│  1. Validate input      │
│  2. Check email exists  │
│  3. Hash password       │
│  4. Create user record  │
└──────┬──────────────────┘
       │
       ├─→ INSERT INTO users
       │
┌──────▼──────────────────┐
│  PostgreSQL Database     │
│  users table             │
└──────┬──────────────────┘
       │ 3. Return user object
       │
┌──────▼──────────────────┐
│  Backend Response        │
│  {id, email, username}   │
└──────┬──────────────────┘
       │
       ├─→ 201 Created + Redirect
       │
┌──────▼──────────────────┐
│  Frontend (Port 8001)    │
│  Redirect to /login      │
└──────┬──────────────────┘
       │
       └─→ Success message shown
```

### Request Flow - Code Submission & Execution

```
┌─────────────┐
│   Client    │
│  (Browser)  │
└──────┬──────┘
       │ 1. User submits code
       │
       ├─→ POST /submissions
       │   {problem_id, code, language}
       │
┌──────▼──────────────────┐
│  Frontend (Port 8001)    │
│  Code Editor            │
└──────┬──────────────────┘
       │
       ├─→ POST /api/v1/submissions
       │
┌──────▼──────────────────┐
│  Backend (Port 8000)     │
│  2. Validate submission  │
│  3. Create submission    │
│  4. Queue task          │
└──────┬──────────────────┘
       │
       ├─→ INSERT INTO submissions
       │   (status=PENDING)
       │
┌──────▼──────────────────┐
│  PostgreSQL Database     │
│  submissions table       │
└──────┬──────────────────┘
       │
       ├─→ Push to Redis Task Queue
       │
┌──────▼──────────────────┐
│  Redis Message Queue     │
│  Task: {exec_config}     │
└──────┬──────────────────┘
       │
       ├─→ 202 Accepted (return task_id)
       │
┌──────▼──────────────────┐
│  Frontend               │
│  Show "Processing..."   │
└──────┬──────────────────┘
       │ 5. Poll for results
       │
       ├─→ GET /submissions/{id}/status
       │   (every 1 second)
       │
┌──────▼──────────────────────────┐
│  Celery Worker (Background)      │
│  6. Pick up task from queue      │
│  7. Spin up Docker container     │
│  8. Execute user code            │
│  9. Run test cases               │
│  10. Compare outputs             │
│  11. Update submission status    │
└──────┬──────────────────────────┘
       │
       ├─→ UPDATE submissions SET status=PASSED/FAILED
       │
┌──────▼──────────────────┐
│  PostgreSQL Database     │
│  Update submission       │
│  + results + metrics     │
└──────┬──────────────────┘
       │
       ├─→ Return {status, results, metrics}
       │
┌──────▼──────────────────┐
│  Frontend               │
│  Display results        │
│  • Test cases passed    │
│  • Execution time       │
│  • Memory used          │
│  • Error messages       │
└──────┬──────────────────┘
       │
       └─→ User sees final results
```

---

## Data Flow

### Authentication Flow

```
User Input (email, password)
         │
         ▼
┌─────────────────────────────────────────┐
│  Frontend Authentication Form           │
│  • Validate format locally              │
│  • Submit via POST /auth/login          │
└─────────────────────┬───────────────────┘
                      │
                      ▼
            POST /api/v1/auth/login
            {email, password}
                      │
                      ▼
        ┌──────────────────────────┐
        │ Backend Validation       │
        │ • Check email exists     │
        │ • Verify password hash   │
        └──────────────┬───────────┘
                       │
           ┌───────────┴───────┐
           │                   │
       Invalid           Valid
           │                   │
           ▼                   ▼
      ↩ 401 Unauthorized   Generate JWT Token
      Error Message         (Header + Payload + Signature)
                                    │
                                    ▼
                        Store JWT in HTTP-Only Cookie
                        Set-Cookie: access_token=...
                                    │
                                    ▼
                        ↩ 200 OK + Redirect to /problems
                                    │
                                    ▼
                        Frontend stores token in memory
                        Include in subsequent requests
                        Authorization: Bearer <token>
                                    │
                                    ▼
                        Backend validates JWT on each request
                        Extract user info from token
                        Attach user to request context
```

### Database Relationships

```
┌─────────────────────────────────────────────────────────────────────┐
│                        DATABASE SCHEMA                              │
├─────────────────────────────────────────────────────────────────────┤
│                                                                       │
│  ┌──────────────────────────────┐                                   │
│  │        users                 │                                   │
│  ├──────────────────────────────┤                                   │
│  │ ◆ id (UUID, PK)             │                                   │
│  │ ○ email (VARCHAR, UNIQUE)    │                                   │
│  │ ○ username (VARCHAR, UNIQUE) │                                   │
│  │ ○ hashed_password (TEXT)     │                                   │
│  │ ○ full_name (VARCHAR)        │                                   │
│  │ ○ is_active (BOOLEAN)        │                                   │
│  │ ○ is_superuser (BOOLEAN)     │                                   │
│  │ ○ created_at (TIMESTAMP)     │                                   │
│  │ ○ updated_at (TIMESTAMP)     │                                   │
│  └────────────┬──────────────────┘                                   │
│               │                                                      │
│               │ 1:N (created_by)                                    │
│               │                                                      │
│  ┌────────────▼──────────────────┐         ┌──────────────────────┐│
│  │     problems                  │         │   test_cases        ││
│  ├──────────────────────────────┤         ├──────────────────────┤│
│  │ ◆ id (UUID, PK)             │         │ ◆ id (UUID, PK)     ││
│  │ ○ title (VARCHAR)            │         │ ○ problem_id (FK)   ││
│  │ ○ description (TEXT)         │   1:N   │ ○ input (TEXT)      ││
│  │ ○ difficulty (ENUM)          │────────→ ○ expected_out (TEXT)││
│  │ ○ time_limit (INTEGER)       │         │ ○ is_visible (BOOL) ││
│  │ ○ memory_limit (INTEGER)     │         │ ○ created_at (TS)   ││
│  │ ○ created_by (FK → users)    │         └──────────────────────┘│
│  │ ○ is_active (BOOLEAN)        │                                  │
│  │ ○ created_at (TIMESTAMP)     │                                  │
│  │ ○ updated_at (TIMESTAMP)     │                                  │
│  └────────────┬──────────────────┘                                  │
│               │                                                      │
│               │ 1:N                                                 │
│               │                                                      │
│  ┌────────────▼──────────────────┐  ┌────────────────────────────┐ │
│  │   submissions                 │  │  Execution Metrics         │ │
│  ├──────────────────────────────┤  ├────────────────────────────┤ │
│  │ ◆ id (UUID, PK)             │  │ • execution_time (FLOAT)   │ │
│  │ ○ user_id (FK → users)       │──→ • memory_used (FLOAT)     │ │
│  │ ○ problem_id (FK → problems) │  │ • error_message (TEXT)     │ │
│  │ ○ code (TEXT)               │  │ • test_results (JSON)      │ │
│  │ ○ language (VARCHAR)        │  └────────────────────────────┘ │
│  │ ○ status (ENUM)             │                                  │
│  │ ○ created_at (TIMESTAMP)     │                                  │
│  │ ○ updated_at (TIMESTAMP)     │                                  │
│  └──────────────────────────────┘                                  │
│                                                                       │
└─────────────────────────────────────────────────────────────────────┘

Legend:
◆ = Primary Key
○ = Regular Column
FK = Foreign Key
1:N = One-to-Many Relationship
```

---

## Deployment Architecture

### Local Development Setup

```
Developer Machine
├─ Python 3.11 (.venv)
├─ VS Code / IDE
├─ Docker & Docker Compose
│
├─ Services (Running Locally)
│  ├─ Backend API      (localhost:8000)
│  ├─ Frontend Server  (localhost:8001)
│  ├─ PostgreSQL       (localhost:5432)  [Docker Container]
│  └─ Redis           (localhost:6379)  [Docker Container]
│
└─ Configuration Files
   ├─ .env (local)
   ├─ docker-compose.yml
   └─ docker-compose.override.yml (if needed)
```

### Docker Compose Architecture

```
┌──────────────────────────────────────────────────────────┐
│           Docker Compose Network                         │
├──────────────────────────────────────────────────────────┤
│                                                            │
│  ┌────────────────────────────────────────────────────┐ │
│  │  frontend                                          │ │
│  │  • Image: python:3.11-slim                         │ │
│  │  • Port: 8001:8001                                 │ │
│  │  • Command: uvicorn app:app --reload              │ │
│  │  • Depends on: backend                             │ │
│  └────────────────────────────────────────────────────┘ │
│                                                            │
│  ┌────────────────────────────────────────────────────┐ │
│  │  backend                                           │ │
│  │  • Image: python:3.11-slim                         │ │
│  │  • Port: 8000:8000                                 │ │
│  │  • Command: uvicorn app.main:app --reload         │ │
│  │  • Depends on: postgres, redis                     │ │
│  │  • Env Vars: DATABASE_URL, SECRET_KEY, etc.       │ │
│  └────────────────────────────────────────────────────┘ │
│                                                            │
│  ┌────────────────────────────────────────────────────┐ │
│  │  postgres                                          │ │
│  │  • Image: postgres:15-alpine                       │ │
│  │  • Port: 5432:5432                                 │ │
│  │  • Environment:                                    │ │
│  │    - POSTGRES_USER=postgres                        │ │
│  │    - POSTGRES_PASSWORD=postgres                    │ │
│  │    - POSTGRES_DB=cloud_code_platform             │ │
│  │  • Volumes: postgres_data                          │ │
│  └────────────────────────────────────────────────────┘ │
│                                                            │
│  ┌────────────────────────────────────────────────────┐ │
│  │  redis                                             │ │
│  │  • Image: redis:7-alpine                           │ │
│  │  • Port: 6379:6379                                 │ │
│  │  • Volumes: redis_data                             │ │
│  └────────────────────────────────────────────────────┘ │
│                                                            │
│  ┌────────────────────────────────────────────────────┐ │
│  │  sandbox  (Code Execution)                         │ │
│  │  • Image: python:3.11-slim                         │ │
│  │  • Isolated network                                │ │
│  │  • Resource limits applied                         │ │
│  │  • Read-only filesystem                            │ │
│  └────────────────────────────────────────────────────┘ │
│                                                            │
└──────────────────────────────────────────────────────────┘
```

### AWS Deployment Architecture (CloudFormation)

```
┌─────────────────────────────────────────────────────────┐
│              AWS Infrastructure                         │
├─────────────────────────────────────────────────────────┤
│                                                           │
│  ┌──────────────────────────────────────────────────┐  │
│  │  Route 53 / CloudFront (CDN)                     │  │
│  │  • Domain routing                                │  │
│  │  • Static asset caching                          │  │
│  └─────────────────────────────────────────────────┬┘  │
│                                                    │    │
│  ┌────────────────────────────────────────────────▼┐  │
│  │  Application Load Balancer (ALB)                │  │
│  │  • HTTPS termination                            │  │
│  │  • Path-based routing                           │  │
│  │  • Health checks                                │  │
│  └────────────┬─────────────────────────────────────┘  │
│               │                                         │
│      ┌────────┴────────┐                               │
│      │                 │                               │
│  ┌───▼──────────────────────────┐  ┌───────────────┐  │
│  │  EC2 Auto Scaling Group      │  │  ECS/ECR      │  │
│  │  • Backend Instances (2+)    │  │  • Image repos│  │
│  │  • Frontend Instances (1+)   │  │  • Registry   │  │
│  │  • Celery Workers (2+)       │  └───────────────┘  │
│  └───┬──────────────────────────┘                      │
│      │                                                  │
│      │        ┌─────────────────┬────────────────┐    │
│      │        │                 │                │    │
│  ┌───▼────────▼─┐  ┌───────────▼──┐  ┌────────▼─┐   │
│  │ RDS Aurora   │  │ ElastiCache  │  │   S3     │   │
│  │ PostgreSQL   │  │  (Redis)     │  │ Buckets  │   │
│  │ • Encrypted  │  │              │  │ • Logs   │   │
│  │ • Backups    │  │              │  │ • Assets │   │
│  │ • Multi-AZ   │  │              │  │          │   │
│  └──────────────┘  └──────────────┘  └──────────┘   │
│                                                       │
│  ┌──────────────────────────────────────────────┐   │
│  │  CloudWatch / Monitoring                     │   │
│  │  • Metrics & Alarms                          │   │
│  │  • Log aggregation                           │   │
│  │  • Performance monitoring                    │   │
│  └──────────────────────────────────────────────┘   │
│                                                       │
│  ┌──────────────────────────────────────────────┐   │
│  │  Security Groups & Network ACLs              │   │
│  │  • Inbound: HTTP/HTTPS only                  │   │
│  │  • VPC isolation                             │   │
│  │  • IAM roles & policies                      │   │
│  └──────────────────────────────────────────────┘   │
│                                                       │
└─────────────────────────────────────────────────────┘
```

---

## Security Architecture

### JWT Authentication Flow

```
┌──────────────────────────────────────────────────────────┐
│           JWT Token Lifecycle                            │
├──────────────────────────────────────────────────────────┤
│                                                            │
│  1. USER LOGIN                                            │
│     POST /api/v1/auth/login                              │
│     ├─ Verify credentials                               │
│     └─ Generate JWT token                               │
│        │                                                  │
│        └─ Header.Payload.Signature                      │
│           • Header: {alg: "HS256", typ: "JWT"}         │
│           • Payload: {sub: user_id, exp: ..., ...}     │
│           • Signature: HMAC-SHA256(Header.Payload)     │
│                                                            │
│  2. STORE TOKEN                                          │
│     Set-Cookie: access_token=<jwt>                       │
│     ├─ HttpOnly flag (no JS access)                     │
│     ├─ Secure flag (HTTPS only)                        │
│     ├─ SameSite=Strict (CSRF protection)               │
│     └─ Expires: 30 minutes (configurable)              │
│                                                            │
│  3. PROTECTED REQUESTS                                   │
│     GET /api/v1/auth/me                                 │
│     ├─ Frontend sends cookie automatically              │
│     ├─ Backend extracts token from header               │
│     ├─ Verify signature using SECRET_KEY                │
│     ├─ Check token expiration                           │
│     └─ Return authenticated user                         │
│                                                            │
│  4. TOKEN REFRESH (New Feature)                          │
│     POST /api/v1/auth/refresh                           │
│     └─ Issue new token before expiration                │
│                                                            │
│  5. TOKEN EXPIRATION                                     │
│     Auto-logout after 30 minutes                        │
│     └─ User redirected to login                         │
│                                                            │
└──────────────────────────────────────────────────────────┘
```

### Password Security

```
User Registration/Password Update:

1. Input: Plain text password (transmitted over HTTPS)
   
2. Validation:
   ├─ Minimum length: 8 characters
   ├─ Complexity: [uppercase, lowercase, number, special]
   └─ Not common passwords (checked against list)

3. Hashing (Passlib + Bcrypt):
   ├─ Salt: Generated automatically
   ├─ Rounds: 12 (configurable)
   └─ Output: 60-character hash

4. Storage:
   ├─ Database: hashed_password column (TEXT)
   ├─ Never store plain passwords
   └─ Each password uniquely salted

5. Authentication:
   ├─ Retrieve hashed_password from DB
   ├─ Hash provided password with stored salt
   ├─ Compare hashes (constant-time)
   └─ Return result (True/False)
```

### Code Execution Security

```
┌──────────────────────────────────────────────────────┐
│     Sandbox Execution Isolation Layers               │
├──────────────────────────────────────────────────────┤
│                                                        │
│  Layer 1: Docker Container                           │
│  ├─ Isolated filesystem (copy-on-write)             │
│  ├─ Separate network namespace                       │
│  ├─ Limited system call access (seccomp)             │
│  └─ Resource constraints (memory, CPU)              │
│                                                        │
│  Layer 2: seccomp Profile                            │
│  ├─ Whitelist allowed syscalls                       │
│  ├─ Block dangerous operations:                      │
│  │  ├─ fork/clone (prevent process multiplication)  │
│  │  ├─ exec (prevent injecting commands)            │
│  │  ├─ socket (prevent network access)              │
│  │  ├─ open_at (filesystem restrictions)            │
│  │  └─ ptrace (prevent debugging parent)            │
│  └─ Audit blocked calls                             │
│                                                        │
│  Layer 3: Runtime Constraints                        │
│  ├─ Memory: 256MB limit                              │
│  ├─ CPU: 1 core limit                                │
│  ├─ Timeout: 5 seconds hard limit                    │
│  ├─ PID limit: 100 max processes                     │
│  └─ Disk I/O: Read-only mount                       │
│                                                        │
│  Layer 4: Network Isolation                          │
│  ├─ --network none (no network access)              │
│  ├─ No DNS resolution                                │
│  ├─ No external connections                          │
│  └─ No localhost connections                         │
│                                                        │
│  Layer 5: Filesystem Isolation                       │
│  ├─ /tmp: writable, ramdisk (volatile)              │
│  ├─ /home: read-only code                            │
│  ├─ /sys, /proc: restricted mount options           │
│  └─ No access to: /boot, /etc, /var, host files    │
│                                                        │
└──────────────────────────────────────────────────────┘
```

---

## Database Schema

### Detailed ERD (Entity Relationship Diagram)

```
Referenced Tables:

┌─────────────────────────────────────────────────────────┐
│                      USERS                              │
├──────────────────────┬──────────────────────────────────┤
│ Column Name          │ Type & Constraints               │
├──────────────────────┼──────────────────────────────────┤
│ id (PK)             │ UUID PRIMARY KEY DEFAULT gen_uuid│
│ email (UNIQUE)      │ VARCHAR(255) UNIQUE NOT NULL     │
│ username (UNIQUE)   │ VARCHAR(100) UNIQUE NOT NULL     │
│ hashed_password     │ VARCHAR(255) NOT NULL            │
│ full_name           │ VARCHAR(255)                      │
│ is_active           │ BOOLEAN DEFAULT TRUE              │
│ is_superuser        │ BOOLEAN DEFAULT FALSE             │
│ created_at          │ TIMESTAMP DEFAULT NOW()           │
│ updated_at          │ TIMESTAMP DEFAULT NOW()           │
├──────────────────────┴──────────────────────────────────┤
│ Indexes:                                               │
│ - email (UNIQUE)                                       │
│ - username (UNIQUE)                                    │
│ - (is_active, created_at) for filtering              │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                   PROBLEMS                              │
├──────────────────────┬──────────────────────────────────┤
│ Column Name          │ Type & Constraints               │
├──────────────────────┼──────────────────────────────────┤
│ id (PK)             │ UUID PRIMARY KEY DEFAULT gen_uuid│
│ title               │ VARCHAR(255) NOT NULL            │
│ description         │ TEXT NOT NULL                     │
│ difficulty          │ ENUM('EASY', 'MEDIUM', 'HARD')  │
│ time_limit          │ INTEGER (seconds) DEFAULT 5      │
│ memory_limit        │ INTEGER (MB) DEFAULT 256         │
│ created_by (FK)     │ UUID NOT NULL → USERS(id)       │
│ is_active           │ BOOLEAN DEFAULT TRUE              │
│ created_at          │ TIMESTAMP DEFAULT NOW()           │
│ updated_at          │ TIMESTAMP DEFAULT NOW()           │
├──────────────────────┴──────────────────────────────────┤
│ Indexes:                                               │
│ - created_by (FK)                                      │
│ - (difficulty, is_active)                              │
│ - (created_at DESC) for sorting                       │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                  TEST_CASES                             │
├──────────────────────┬──────────────────────────────────┤
│ Column Name          │ Type & Constraints               │
├──────────────────────┼──────────────────────────────────┤
│ id (PK)             │ UUID PRIMARY KEY DEFAULT gen_uuid│
│ problem_id (FK)     │ UUID NOT NULL → PROBLEMS(id)    │
│ input               │ TEXT NOT NULL                     │
│ expected_output     │ TEXT NOT NULL                     │
│ is_visible          │ BOOLEAN DEFAULT FALSE             │
│ order               │ INTEGER DEFAULT 0                │
│ created_at          │ TIMESTAMP DEFAULT NOW()           │
├──────────────────────┴──────────────────────────────────┤
│ Foreign Key:                                           │
│ - problem_id CASCADE DELETE                            │
│ Indexes:                                               │
│ - problem_id                                           │
│ - (problem_id, order) for sorting                     │
└─────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────┐
│                 SUBMISSIONS                             │
├──────────────────────┬──────────────────────────────────┤
│ Column Name          │ Type & Constraints               │
├──────────────────────┼──────────────────────────────────┤
│ id (PK)             │ UUID PRIMARY KEY DEFAULT gen_uuid│
│ user_id (FK)        │ UUID NOT NULL → USERS(id)       │
│ problem_id (FK)     │ UUID NOT NULL → PROBLEMS(id)    │
│ code                │ TEXT NOT NULL                     │
│ language            │ VARCHAR(50) DEFAULT 'python'     │
│ status              │ ENUM('PENDING', 'RUNNING',      │
│                     │       'PASSED', 'FAILED')        │
│ execution_time      │ FLOAT (seconds)                   │
│ memory_used         │ FLOAT (MB)                        │
│ error_message       │ TEXT                              │
│ test_case_results   │ JSONB (array of results)         │
│ created_at          │ TIMESTAMP DEFAULT NOW()           │
│ updated_at          │ TIMESTAMP DEFAULT NOW()           │
├──────────────────────┴──────────────────────────────────┤
│ Foreign Keys:                                          │
│ - user_id                                              │
│ - problem_id                                           │
│ Indexes:                                               │
│ - (user_id, created_at DESC) for user submissions      │
│ - (problem_id, user_id) for stats                      │
│ - (status) for filtering                              │
└─────────────────────────────────────────────────────────┘
```

---

## Performance Optimization

### Caching Strategy

```
┌──────────────────────────────────────────────────┐
│         Redis Caching Layers                     │
├──────────────────────────────────────────────────┤
│                                                    │
│  Cache-Aside Pattern:                            │
│                                                    │
│  1. Request comes in                             │
│  2. Check Redis cache (O(1))                     │
│  3. If hit → return (reduce DB load)             │
│  4. If miss → query database                     │
│  5. Update cache with TTL                        │
│                                                    │
│  Cached Objects:                                 │
│  ├─ User profiles (TTL: 1 hour)                 │
│  ├─ Problem listings (TTL: 30 mins)             │
│  ├─ Test case data (TTL: 1 hour)                │
│  ├─ Leaderboard stats (TTL: 5 mins)             │
│  └─ Session tokens (TTL: until expiry)          │
│                                                    │
│  Invalidation Strategy:                          │
│  ├─ Time-based (TTL expiration)                 │
│  ├─ Event-based (on data update)                │
│  └─ Manual (admin cache control)                │
│                                                    │
└──────────────────────────────────────────────────┘
```

### Database Indexing Strategy

```
Query Type                  Index Strategy
────────────────────────────────────────────
SELECT * FROM users        Single column (email, username)
WHERE email = 'test@...'

SELECT * FROM problems     Compound index (created_by, is_active)
WHERE created_by = ? 
AND is_active = true

SELECT * FROM submissions  Compound index (user_id, created_at DESC)
WHERE user_id = ?
ORDER BY created_at DESC
LIMIT 10

SELECT * FROM submissions  Single column (status)
WHERE status = 'PENDING'

SELECT * FROM test_cases   Compound index (problem_id, order)
WHERE problem_id = ?
ORDER BY order ASC
```

---

## Technology Stack Details

### Backend Services

- **FastAPI 0.104.1**
  - Async request handling
  - Automatic API documentation (Swagger/OpenAPI)
  - Built-in validation (Pydantic)

- **Uvicorn 0.28.0**
  - ASGI application server
  - Multi-worker support
  - Reload on code changes (development)

- **SQLAlchemy 2.0.47**
  - ORM for database interactions
  - Connection pooling
  - Query composition and optimization

- **PostgreSQL 15**
  - ACID compliance
  - JSON/JSONB support
  - Advanced indexing features
  - Enum types for status fields

- **AsyncPG 0.31.0**
  - Async PostgreSQL driver
  - High performance
  - Connection pooling with NullPool

- **Pydantic 2.12.5**
  - Data validation
  - Type hints
  - JSON schema generation

- **Celery 5.3.4**
  - Distributed task queue
  - Worker-based processing
  - Result backends

- **Redis 7-alpine**
  - Message broker (Celery)
  - Cache backend
  - Session store

---

## Development Workflow

### Local Development Cycle

```
1. Code Changes
   ├─ Edit Python files
   └─ Uvicorn auto-reload detects changes

2. Testing
   ├─ Unit tests
   ├─ API tests (requests library)
   └─ Integration tests

3. Debugging
   ├─ Logs in terminal
   ├─ FastAPI docs at /docs
   └─ Database inspection via psql

4. Git
   ├─ Commit changes
   ├─ Push to branch
   └─ Create pull request

5. CI/CD (Future)
   ├─ Automated testing
   ├─ Linting & formatting
   ├─ Docker build & push
   └─ Deployment to staging/prod
```

---

## Scalability Considerations

### Horizontal Scaling

```
As traffic increases:

Current Setup (Single Instance):
  Backend (1) → Database (1) → Issues with load

Scaled Setup (Multiple Instances):
  
  ┌─ Backend Instance 1 ─┐
  ├─ Backend Instance 2 ─┤─ Load Balancer ─ Database Cluster ─ Read Replicas
  └─ Backend Instance N ─┘
  
  ┌─ Worker Instance 1 ──┐
  ├─ Worker Instance 2 ──┤─ Shared Redis ─ Task Queue
  └─ Worker Instance N ──┘
```

### Database Optimization

```
Strategies:

1. Read Replicas
   ├─ Separate write master
   ├─ Multiple read-only replicas
   └─ Route read queries to replicas

2. Connection Pooling
   ├─ Reuse connections
   ├─ Reduce connection overhead
   └─ Configure pool size based on load

3. Query Optimization
   ├─ Proper indexing
   ├─ Query caching
   └─ Avoid N+1 queries (eager loading)

4. Partitioning
   ├─ Time-based (submissions by month)
   ├─ User-based (sharding)
   └─ Read/write splitting
```

---

Last Updated: February 2026
Document Version: 1.0
