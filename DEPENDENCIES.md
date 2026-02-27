# Dependencies Guide

This document explains all the dependency files and how to install them for the Cloud-Based Coding Platform.

## 📦 **Dependency Files**

### **Backend Dependencies**
- **`backend/requirements.txt`** - Python dependencies for the FastAPI backend
- **`requirements.txt`** - Complete Python dependencies (master file)

### **Frontend Dependencies**
- **`frontend/package.json`** - Node.js dependencies for the React frontend
- **`frontend-requirements.json`** - Frontend dependencies in standalone format

### **Installation Scripts**
- **`install-dependencies.sh`** - Automated installation script for all dependencies

## 🚀 **Quick Installation**

### **Option 1: Automated Installation (Recommended)**
```bash
# Install all dependencies automatically
./install-dependencies.sh

# Or install specific components
./install-dependencies.sh python    # Backend only
./install-dependencies.sh node      # Frontend only
./install-dependencies.sh global    # Global tools
./install-dependencies.sh env       # Environment files
```

### **Option 2: Manual Installation**

#### **Backend (Python)**
```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

#### **Frontend (Node.js)**
```bash
cd frontend

# Install dependencies
npm install
```

## 📋 **Complete Dependency List**

### **Backend Dependencies (Python)**

#### **Core Framework**
- `fastapi==0.104.1` - Web framework
- `uvicorn[standard]==0.24.0` - ASGI server

#### **Database**
- `sqlalchemy==2.0.23` - ORM
- `asyncpg==0.29.0` - Async PostgreSQL driver
- `psycopg2-binary==2.9.9` - PostgreSQL adapter

#### **Authentication & Security**
- `python-jose[cryptography]==3.3.0` - JWT handling
- `passlib[bcrypt]==1.7.4` - Password hashing
- `python-multipart==0.0.6` - Form data parsing

#### **Configuration**
- `pydantic-settings==2.1.0` - Settings management

#### **Task Queue**
- `celery==5.3.4` - Async task queue
- `redis==5.0.1` - Message broker

#### **HTTP Client**
- `httpx==0.25.2` - HTTP client

#### **Production Hardening**
- `slowapi==0.1.9` - Rate limiting
- `psutil==5.9.6` - System monitoring

#### **Development & Testing**
- `pytest==7.4.3` - Testing framework
- `pytest-asyncio==0.21.1` - Async testing
- `black==23.11.0` - Code formatting
- `isort==5.12.0` - Import sorting
- `flake8==6.1.0` - Linting
- `mypy==1.7.1` - Type checking

#### **Utilities**
- `python-dotenv==1.0.0` - Environment variables
- `aiofiles==23.2.1` - Async file operations

### **Frontend Dependencies (Node.js)**

#### **Core Framework**
- `react: ^18.2.0` - UI framework
- `react-dom: ^18.2.0` - DOM renderer
- `react-router-dom: ^6.20.1` - Client-side routing

#### **HTTP Client**
- `axios: ^1.6.2` - HTTP client

#### **UI Components**
- `@headlessui/react: ^1.7.17` - Unstyled components
- `@heroicons/react: ^2.0.18` - Icon library

#### **Code Editor**
- `@monaco-editor/react: ^4.6.0` - VS Code editor
- `monaco-editor: ^0.44.0` - Editor core

#### **Styling**
- `clsx: ^2.0.0` - Conditional class names
- `tailwind-merge: ^2.0.0` - Tailwind utility merging

#### **Development Tools**
- `@types/react: ^18.2.37` - TypeScript types
- `@types/react-dom: ^18.2.15` - React DOM types
- `@typescript-eslint/eslint-plugin: ^6.10.0` - ESLint plugin
- `@typescript-eslint/parser: ^6.10.0` - ESLint parser
- `@vitejs/plugin-react: ^4.1.1` - Vite React plugin
- `autoprefixer: ^10.4.16` - CSS prefixing
- `eslint: ^8.53.0` - Linting
- `eslint-plugin-react-hooks: ^4.6.0` - React hooks linting
- `eslint-plugin-react-refresh: ^0.4.4` - React refresh linting
- `postcss: ^8.4.32` - CSS processing
- `tailwindcss: ^3.3.6` - CSS framework
- `typescript: ^5.2.2` - TypeScript
- `vite: ^5.0.0` - Build tool

## 🔧 **Environment Setup**

### **Backend Environment Variables**
Create `backend/.env`:
```bash
DATABASE_URL=postgresql+psycopg2://postgres:postgres@localhost:5432/cloud_code_platform
REDIS_URL=redis://localhost:6379/0
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
DEBUG=True
```

### **Frontend Environment Variables**
Create `frontend/.env`:
```bash
VITE_API_URL=http://localhost:8000
```

## 🐳 **Docker Dependencies**

The platform uses Docker for containerization. Ensure you have:

- **Docker** - Container runtime
- **Docker Compose** - Multi-container orchestration

### **Docker Images Used**
- `postgres:15-alpine` - Database
- `redis:7-alpine` - Cache/Message broker
- `python:3.11-slim` - Backend runtime
- `node:18-alpine` - Frontend runtime

## 🌐 **Global Dependencies**

### **Required**
- **Python 3.10+** - Backend language
- **Node.js 18+** - Frontend language
- **npm** - Node.js package manager

### **Optional but Recommended**
- **Docker & Docker Compose** - Containerization
- **AWS CLI** - Cloud deployment
- **Git** - Version control

## 🧪 **Testing Dependencies**

### **Backend Testing**
```bash
# Run tests
cd backend
source venv/bin/activate
pytest tests/

# Run with coverage
pytest tests/ --cov=app
```

### **Frontend Testing**
```bash
# Run tests
cd frontend
npm test

# Run linting
npm run lint
```

## 📚 **Installation Troubleshooting**

### **Common Issues**

#### **Python Dependencies**
```bash
# If pip install fails
pip install --upgrade pip setuptools wheel

# If virtual environment issues
python -m venv venv --clear
source venv/bin/activate
pip install -r requirements.txt
```

#### **Node.js Dependencies**
```bash
# If npm install fails
npm cache clean --force
rm -rf node_modules package-lock.json
npm install

# If permission issues (Linux/Mac)
sudo chown -R $(whoami) ~/.npm
```

#### **Docker Issues**
```bash
# If Docker Compose fails
docker system prune -f
docker-compose down
docker-compose up --build
```

## 🔄 **Keeping Dependencies Updated**

### **Python Dependencies**
```bash
# Check for updates
pip list --outdated

# Update specific package
pip install --upgrade package-name

# Update all (use with caution)
pip freeze | %{$_.split('==')[0]} | %{pip install --upgrade $_}
```

### **Node.js Dependencies**
```bash
# Check for updates
npm outdated

# Update specific package
npm update package-name

# Update all
npm update

# Update to latest (use with caution)
npm update --save
```

## 📖 **Next Steps**

After installing dependencies:

1. **Set up environment variables** (see `.env` files)
2. **Start the database and Redis** (Docker or local)
3. **Run the platform** (see `QUICK_START.md`)
4. **Test the installation** (see `RUNNING_STEPS.md`)

## 🆘 **Need Help?**

- **Installation Issues**: Check `RUNNING_STEPS.md`
- **Quick Start**: See `QUICK_START.md`
- **Project Overview**: Read `README.md`
- **Production Deployment**: Review `aws-deployment/README.md`

---

**All dependencies are now ready! 🎉**