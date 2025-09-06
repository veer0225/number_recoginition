#!/usr/bin/env python3
"""
ANPR System Setup Script
This script sets up the ANPR system to run without Docker
"""

import os
import sys
import subprocess
import platform
from pathlib import Path

def run_command(command, cwd=None, shell=True):
    """Run a command and return the result"""
    try:
        result = subprocess.run(command, shell=shell, cwd=cwd, capture_output=True, text=True)
        if result.returncode != 0:
            print(f"Error running command: {command}")
            print(f"Error: {result.stderr}")
            return False
        print(f"Success: {command}")
        return True
    except Exception as e:
        print(f"Exception running command {command}: {e}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 9):
        print("Error: Python 3.9+ is required")
        return False
    print(f"Python version: {version.major}.{version.minor}.{version.micro} ✓")
    return True

def check_node_version():
    """Check if Node.js is installed and version is compatible"""
    try:
        result = subprocess.run(["node", "--version"], capture_output=True, text=True)
        if result.returncode != 0:
            print("Error: Node.js is not installed")
            return False
        
        version = result.stdout.strip().replace('v', '')
        major_version = int(version.split('.')[0])
        if major_version < 18:
            print(f"Error: Node.js 18+ is required, found {version}")
            return False
        
        print(f"Node.js version: {version} ✓")
        return True
    except Exception as e:
        print(f"Error checking Node.js: {e}")
        return False

def setup_backend():
    """Setup Python backend"""
    print("\n=== Setting up Backend ===")
    
    backend_dir = Path("backend")
    if not backend_dir.exists():
        print("Error: Backend directory not found")
        return False
    
    # Create virtual environment
    venv_path = backend_dir / "venv"
    if not venv_path.exists():
        print("Creating Python virtual environment...")
        if not run_command("python -m venv venv", cwd=backend_dir):
            return False
    
    # Determine activation script based on OS
    if platform.system() == "Windows":
        activate_script = venv_path / "Scripts" / "activate.bat"
        pip_cmd = str(venv_path / "Scripts" / "pip")
    else:
        activate_script = venv_path / "bin" / "activate"
        pip_cmd = str(venv_path / "bin" / "pip")
    
    # Install requirements
    print("Installing Python dependencies...")
    if not run_command(f"{pip_cmd} install --upgrade pip", cwd=backend_dir):
        return False
    
    if not run_command(f"{pip_cmd} install -r requirements.txt", cwd=backend_dir):
        return False
    
    # Create necessary directories
    directories = ["uploads", "ai-models", "logs"]
    for directory in directories:
        dir_path = backend_dir / directory
        dir_path.mkdir(exist_ok=True)
        print(f"Created directory: {dir_path}")
    
    # Create .env file if it doesn't exist
    env_file = backend_dir / ".env"
    if not env_file.exists():
        env_example = backend_dir / "env.example"
        if env_example.exists():
            env_file.write_text(env_example.read_text())
            print(f"Created .env file from env.example")
    
    print("Backend setup completed ✓")
    return True

def setup_frontend():
    """Setup React frontend"""
    print("\n=== Setting up Frontend ===")
    
    frontend_dir = Path("frontend")
    if not frontend_dir.exists():
        print("Error: Frontend directory not found")
        return False
    
    # Install npm dependencies
    print("Installing Node.js dependencies...")
    if not run_command("npm install", cwd=frontend_dir):
        return False
    
    # Create .env file if it doesn't exist
    env_file = frontend_dir / ".env"
    if not env_file.exists():
        env_example = frontend_dir / "env.example"
        if env_example.exists():
            env_file.write_text(env_example.read_text())
            print(f"Created .env file from env.example")
    
    print("Frontend setup completed ✓")
    return True

def create_start_scripts():
    """Create start scripts for different platforms"""
    print("\n=== Creating Start Scripts ===")
    
    # Windows batch script
    windows_script = """@echo off
echo Starting ANPR System...

echo Starting PostgreSQL (if installed locally)...
echo Please ensure PostgreSQL is running on localhost:5432

echo Starting Redis (if installed locally)...
echo Please ensure Redis is running on localhost:6379

echo Starting Backend...
start "ANPR Backend" cmd /k "cd backend && venv\\Scripts\\activate && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000"

timeout /t 5 /nobreak > nul

echo Starting Frontend...
start "ANPR Frontend" cmd /k "cd frontend && npm start"

echo ANPR System is starting...
echo Backend will be available at: http://localhost:8000
echo Frontend will be available at: http://localhost:3000
echo API Documentation: http://localhost:8000/docs

pause
"""
    
    # Unix shell script
    unix_script = """#!/bin/bash
echo "Starting ANPR System..."

echo "Starting PostgreSQL (if installed locally)..."
echo "Please ensure PostgreSQL is running on localhost:5432"

echo "Starting Redis (if installed locally)..."
echo "Please ensure Redis is running on localhost:6379"

echo "Starting Backend..."
cd backend
source venv/bin/activate
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

sleep 5

echo "Starting Frontend..."
cd ../frontend
npm start &
FRONTEND_PID=$!

echo "ANPR System is starting..."
echo "Backend will be available at: http://localhost:8000"
echo "Frontend will be available at: http://localhost:3000"
echo "API Documentation: http://localhost:8000/docs"

# Function to cleanup on exit
cleanup() {
    echo "Stopping services..."
    kill $BACKEND_PID 2>/dev/null
    kill $FRONTEND_PID 2>/dev/null
    exit
}

# Trap Ctrl+C
trap cleanup INT

# Wait for processes
wait
"""
    
    # Write scripts
    with open("start_anpr.bat", "w") as f:
        f.write(windows_script)
    
    with open("start_anpr.sh", "w") as f:
        f.write(unix_script)
    
    # Make Unix script executable
    if platform.system() != "Windows":
        os.chmod("start_anpr.sh", 0o755)
    
    print("Start scripts created ✓")
    return True

def create_database_setup():
    """Create database setup instructions"""
    print("\n=== Creating Database Setup Instructions ===")
    
    db_setup = """# Database Setup Instructions

## PostgreSQL Setup

### Option 1: Install PostgreSQL locally
1. Download and install PostgreSQL from https://www.postgresql.org/download/
2. Create a database and user:
   ```sql
   CREATE DATABASE anpr_db;
   CREATE USER anpr_user WITH PASSWORD 'anpr_password';
   GRANT ALL PRIVILEGES ON DATABASE anpr_db TO anpr_user;
   ```
3. Run the initialization script:
   ```bash
   psql -U anpr_user -d anpr_db -f backend/init.sql
   ```

### Option 2: Use Docker for database only
```bash
docker run --name anpr_postgres -e POSTGRES_DB=anpr_db -e POSTGRES_USER=anpr_user -e POSTGRES_PASSWORD=anpr_password -p 5432:5432 -d postgres:14
```

## Redis Setup

### Option 1: Install Redis locally
- Windows: Download from https://github.com/microsoftarchive/redis/releases
- macOS: `brew install redis`
- Linux: `sudo apt-get install redis-server`

### Option 2: Use Docker for Redis only
```bash
docker run --name anpr_redis -p 6379:6379 -d redis:7-alpine
```

## Alternative: Use SQLite (No external dependencies)
If you want to avoid PostgreSQL and Redis, you can modify the backend to use SQLite and in-memory caching.
"""
    
    with open("DATABASE_SETUP.md", "w") as f:
        f.write(db_setup)
    
    print("Database setup instructions created ✓")
    return True

def main():
    """Main setup function"""
    print("ANPR System Setup - Standalone Version")
    print("=====================================")
    
    # Check prerequisites
    if not check_python_version():
        return False
    
    if not check_node_version():
        return False
    
    # Setup components
    if not setup_backend():
        return False
    
    if not setup_frontend():
        return False
    
    if not create_start_scripts():
        return False
    
    if not create_database_setup():
        return False
    
    print("\n" + "="*50)
    print("Setup completed successfully!")
    print("="*50)
    print("\nNext steps:")
    print("1. Set up PostgreSQL and Redis (see DATABASE_SETUP.md)")
    print("2. Run the start script:")
    if platform.system() == "Windows":
        print("   - Double-click start_anpr.bat")
    else:
        print("   - Run: ./start_anpr.sh")
    print("\n3. Access the application:")
    print("   - Frontend: http://localhost:3000")
    print("   - Backend API: http://localhost:8000")
    print("   - API Docs: http://localhost:8000/docs")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
