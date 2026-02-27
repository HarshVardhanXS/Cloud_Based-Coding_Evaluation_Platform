# Cloud-Based Coding Evaluation Platform

A full-stack cloud-based platform for evaluating and executing programming solutions with real-time feedback. Built with FastAPI, PostgreSQL, and Redis.

## 📋 Features

- **User Authentication & Authorization**
  - JWT-based authentication with secure token management
  - User registration and login with email validation
  - Role-based access control (users, superusers)
  - HTTP-only cookie storage for security

- **Coding Problems Management**
  - Create and manage coding challenges with difficulty levels
  - Define multiple test cases per problem
  - Set time and memory limits for code execution
  - Track problem metadata (creation timestamp, activity status)

- **Code Execution & Evaluation**
  - Real-time code execution in isolated sandbox environment
  - Support for multiple programming languages
  - Test case validation with detailed results
  - Error tracking and execution metrics (time, memory)

- **Submission Tracking**
  - Store and organize user code submissions
  - Track submission status (pending, running, passed, failed)
  - Detailed error messages and stack traces
  - Time and memory usage analytics

- **APIs**
  - RESTful API for all platform operations
  - OpenAPI/Swagger documentation built-in
  - FastAPI auto-generated interactive API docs at `/docs`

- **Responsive Web Interface**
  - Jinja2-based server-side rendered templates
  - User authentication interface
  - Code editor with syntax highlighting support
  - Problem browsing and detail views
  - Submission history tracking

## 🏗️ Architecture

### System Components

```
┌────────────────────────────────────────────────────────────────┐
│                     Frontend (Port 8001)                       │
│                   Jinja2 FastAPI Templates                     │
│                                                                │
│  • HTML Templates    • Static Files    • Authentication UI    │
└──────────────────────────┬─────────────────────────────────────┘
                           │
                           │ HTTP Requests/JSON
                           │
┌──────────────────────────▼─────────────────────────────────────┐
│                     API Backend (Port 8000)                     │
│                        FastAPI Server                          │
│                                                                │
│  • Routes (Auth, Problems, Submissions)                       │
│  • Models (SQLAlchemy ORM)                                    │
│  • Services (Business Logic)                                  │
│  • Schemas (Pydantic Validation)                              │
└──────────────────────────┬──────────────────────┬──────────────┘
                           │                      │
                    SQL Queries           Task Queue
                           │                      │
        ┌──────────────────▼──────┐    ┌─────────▼────────┐
        │   PostgreSQL 15 DB      │    │  Redis Cache &   │
        │   (Port 5432)           │    │  Task Queue      │
        │                         │    │  (Port 6379)     │
        │ • Users Table           │    │                  │
        │ • Problems Table        │    │ • Celery Workers │
        │ • Submissions Table     │    │ • Task Results   │
        │ • Test Cases Table      │    │                  │
        └─────────────────────────┘    └──────────────────┘
                                              │
                                              │
                                    ┌─────────▼──────────┐
                                    │ Execution Sandbox   │
                                    │ (Docker Container)  │
                                    │                    │
                                    │ • seccomp profile  │
                                    │ • Resource limits  │
                                    │ • Language runtime │
                                    └────────────────────┘
```

### Technology Stack

| Layer | Technology | Version |
|-------|-----------|---------|
| **Frontend** | FastAPI / Jinja2 | 0.104.1 / 3.1.2 |
| **Backend API** | FastAPI / Uvicorn | 0.104.1 / 0.28.0 |
| **Database** | PostgreSQL | 15-alpine |
| **ORM** | SQLAlchemy | 2.0.47 |
| **Cache/Queue** | Redis | 7-alpine |
| **Async Tasks** | Celery | 5.3.4 |
| **Authentication** | Python-Jose / Passlib | 3.3.0 / 1.7.4 |
| **Validation** | Pydantic | 2.12.5 |
| **Container** | Docker / Docker Compose | Latest |

### Data Models

#### User
- id (UUID, Primary Key)
- email (String, Unique)
- username (String, Unique)
- hashed_password (String)
- full_name (String)
- is_active (Boolean)
- is_superuser (Boolean)
- created_at (DateTime)
- updated_at (DateTime)

#### Problem
- id (UUID, Primary Key)
- title (String)
- description (Text)
- difficulty (Enum: EASY, MEDIUM, HARD)
- time_limit (Integer, seconds)
- memory_limit (Integer, MB)
- created_by (UUID, Foreign Key → User)
- is_active (Boolean)
- created_at (DateTime)
- updated_at (DateTime)

#### TestCase
- id (UUID, Primary Key)
- problem_id (UUID, Foreign Key → Problem)
- input (Text)
- expected_output (Text)
- is_visible (Boolean)
- created_at (DateTime)

#### Submission
- id (UUID, Primary Key)
- user_id (UUID, Foreign Key → User)
- problem_id (UUID, Foreign Key → Problem)
- code (Text)
- language (String: python, cpp, java, etc.)
- status (Enum: PENDING, RUNNING, PASSED, FAILED)
- execution_time (Float, seconds)
- memory_used (Float, MB)
- error_message (Text)
- test_case_results (JSON)
- created_at (DateTime)
- updated_at (DateTime)

## 📦 Prerequisites

- Python 3.11 or higher
- PostgreSQL 15
- Redis 7
- Docker & Docker Compose (optional, for containerization)

## 🚀 Installation & Setup

### Option 1: Local Development (Recommended)

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/cloud-code-platform.git
cd cloud-code-platform
```

2. **Create Python virtual environment**
```bash
python -m venv .venv
# On Windows
.venv\Scripts\Activate.ps1
# On macOS/Linux
source .venv/bin/activate
```

3. **Install dependencies**
```bash
# Install both backend and frontend requirements
pip install -r backend/requirements.txt
```

4. **Set up environment variables**

Create `.env` files for both backend and frontend:

**backend/.env**
```
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/cloud_code_platform
ASYNC_DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/cloud_code_platform
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-min-32-characters-long
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

**frontend/.env**
```
API_BASE_URL=http://localhost:8000/api/v1
SECRET_KEY=your-secret-key-min-32-characters-long
```

5. **Start PostgreSQL and Redis**

If running locally:
```bash
# PostgreSQL (assuming it's installed)
psql -U postgres

# Redis
redis-server
```

Or use Docker:
```bash
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:15-alpine
docker run -d -p 6379:6379 redis:7-alpine
```

6. **Run the backend server**
```bash
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`

7. **Run the frontend server** (in a new terminal)
```bash
cd frontend-python
$env:API_BASE_URL="http://localhost:8000/api/v1"
$env:SECRET_KEY="your-secret-key"
uvicorn app:app --reload --host 0.0.0.0 --port 8001
```

Frontend will be available at: `http://localhost:8001`

### Option 2: Docker Compose

```bash
cd cloud-code-platform
docker-compose up -d
```

Services will be available at:
- Frontend: `http://localhost:8001`
- Backend API: `http://localhost:8000`
- API Documentation: `http://localhost:8000/docs`

## 📚 Usage

### 1. Register & Login
- Navigate to `http://localhost:8001/register`
- Create a new account with email and password
- Login with your credentials

### 2. Browse Problems
- View list of available coding problems
- Click on a problem to see details, description, and test cases
- Review difficulty level and resource constraints

### 3. Submit Solutions
- Open the code editor for a problem
- Write your solution in the supported language
- Submit for automated evaluation
- View test case results and execution metrics

### 4. Check Submissions
- Navigate to "Submissions" to see your submission history
- View status, execution time, memory usage, and error messages

## 📖 API Documentation

Once the backend is running, visit: **`http://localhost:8000/docs`** for interactive Swagger documentation.

### Key Endpoints

**Authentication**
- `POST /api/v1/auth/register` - Create user account
- `POST /api/v1/auth/login` - Get JWT token
- `GET /api/v1/auth/me` - Get current user info

**Problems**
- `GET /api/v1/problems` - List all problems
- `GET /api/v1/problems/{id}` - Get problem details
- `POST /api/v1/problems` - Create problem (admin)
- `GET /api/v1/problems/{id}/test-cases` - Get test cases

**Submissions**
- `POST /api/v1/submissions` - Submit solution
- `GET /api/v1/submissions` - Get user submissions
- `GET /api/v1/submissions/{id}` - Get submission details

## 🗂️ Project Structure

```
cloud-code-platform/
├── backend/                          # FastAPI Backend
│   ├── app/
│   │   ├── main.py                  # FastAPI app, routes, startup
│   │   ├── core/
│   │   │   ├── config.py            # Configuration settings
│   │   │   ├── deps.py              # Dependency injection
│   │   │   └── security.py          # Auth & password utilities
│   │   ├── db/
│   │   │   ├── base.py              # SQLAlchemy base class
│   │   │   └── session.py           # DB session factory
│   │   ├── models/                  # SQLAlchemy ORM models
│   │   │   ├── user.py
│   │   │   ├── problem.py
│   │   │   ├── submission.py
│   │   │   └── test_case.py
│   │   ├── routes/                  # API route handlers
│   │   │   ├── auth.py
│   │   │   ├── problems.py
│   │   │   └── submissions.py
│   │   ├── schemas/                 # Pydantic request/response models
│   │   │   ├── user.py
│   │   │   ├── problem.py
│   │   │   ├── submission.py
│   │   │   └── test_case.py
│   │   ├── services/                # Business logic layer
│   │   │   ├── user.py
│   │   │   ├── problem.py
│   │   │   └── submission.py
│   │   └── worker/                  # Celery tasks
│   │       ├── celery_app.py
│   │       └── tasks.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend-python/                  # Jinja2 Frontend
│   ├── app.py                        # FastAPI frontend server
│   ├── templates/                    # HTML templates
│   │   ├── base.html
│   │   ├── auth/
│   │   │   ├── login.html
│   │   │   └── register.html
│   │   ├── problems/
│   │   │   ├── list.html
│   │   │   └── detail.html
│   │   ├── editor/
│   │   │   └── index.html
│   │   └── submissions/
│   │       └── list.html
│   ├── schemas/                      # Local schema copies
│   ├── static/                       # CSS, JS, images
│   ├── requirements.txt
│   └── Dockerfile
│
├── execution-sandbox/                # Isolated execution environment
│   ├── runner.py                     # Code execution logic
│   ├── seccomp-profile.json          # Security constraints
│   └── Dockerfile
│
├── aws-deployment/                   # AWS deployment configuration
│   ├── cloudformation-template.yaml
│   └── ec2-user-data.sh
│
├── docker-compose.yml                # Multi-container orchestration
├── .gitignore
└── README.md
```

## 🔐 Security Features

- **Authentication**: JWT tokens with configurable expiration
- **Password Security**: bcrypt hashing with salt
- **SQL Injection Prevention**: SQLAlchemy parameterized queries
- **CORS Protection**: Configured CORS middleware
- **HTTPS Redirect**: Optional HTTPS enforcement
- **Rate Limiting**: Slowapi-based request throttling
- **Sandbox Isolation**: seccomp profiles for code execution
- **HTTP-only Cookies**: Secure token storage

## 🧪 Testing

Run backend tests:
```bash
cd backend
pytest tests/
```

## 🐛 Troubleshooting

### Connection Refused on Port 5432
```bash
# Ensure PostgreSQL is running
# Windows PowerShell:
docker run -d -p 5432:5432 -e POSTGRES_PASSWORD=postgres postgres:15-alpine

# macOS/Linux:
brew services start postgresql
```

### Cannot Connect to Redis
```bash
# Ensure Redis is running
# Windows PowerShell:
docker run -d -p 6379:6379 redis:7-alpine

# macOS/Linux:
redis-server
```

### ModuleNotFoundError importing backend
```bash
# Ensure you're in the correct directory:
cd cloud-code-platform/backend
# And virtual environment is activated
```

## 📝 Environment Variables Reference

| Variable | Description | Example |
|----------|-------------|---------|
| `DATABASE_URL` | Sync database connection | `postgresql://user:pass@localhost:5432/dbname` |
| `ASYNC_DATABASE_URL` | Async database connection | `postgresql+asyncpg://user:pass@localhost:5432/dbname` |
| `REDIS_URL` | Redis connection string | `redis://localhost:6379/0` |
| `SECRET_KEY` | JWT signing key (min 32 chars) | `your-secret-key-min-32-characters` |
| `ALGORITHM` | JWT algorithm | `HS256` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration | `30` |
| `API_BASE_URL` | Backend API base URL (frontend) | `http://localhost:8000/api/v1` |

## 🚀 Deployment

### AWS Deployment
See [aws-deployment/](./aws-deployment/) for CloudFormation templates and EC2 configuration.

### Docker Deployment
```bash
docker-compose -f docker-compose.yml up -d --build
```

## 📋 Roadmap

- [ ] WebSocket support for real-time code execution feedback
- [ ] Advanced test case creation UI
- [ ] Leaderboard and rankings
- [ ] Code plagiarism detection
- [ ] Machine learning-based problem recommendations
- [ ] Mobile application
- [ ] Collaborative coding sessions

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Contact: Please I don't want to be contacted , Thank you.

## 🙏 Acknowledgments

- FastAPI framework and community
- SQLAlchemy ORM
- PostgreSQL database
- Redis caching
- Celery distributed task queue

---

**Last Updated**: February 2026
**Maintainer**: Cloud Code Platform Team
