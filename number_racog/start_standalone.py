#!/usr/bin/env python3
"""
ANPR System Standalone Startup Script
This script starts the ANPR system without Docker dependencies
"""

import os
import sys
import subprocess
import time
import threading
import signal
from pathlib import Path

class ANPRStandalone:
    def __init__(self):
        self.backend_process = None
        self.frontend_process = None
        self.running = True
        
    def check_dependencies(self):
        """Check if required dependencies are available"""
        print("Checking dependencies...")
        
        # Check Python
        try:
            import fastapi
            import uvicorn
            print("✓ FastAPI and Uvicorn available")
        except ImportError:
            print("✗ FastAPI or Uvicorn not found. Please install requirements:")
            print("  cd backend && pip install -r requirements_standalone.txt")
            return False
        
        # Check Node.js
        try:
            result = subprocess.run(["node", "--version"], capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✓ Node.js {result.stdout.strip()}")
            else:
                print("✗ Node.js not found")
                return False
        except FileNotFoundError:
            print("✗ Node.js not found")
            return False
        
        # Check if frontend dependencies are installed
        frontend_dir = Path("frontend")
        if not (frontend_dir / "node_modules").exists():
            print("✗ Frontend dependencies not installed. Please run:")
            print("  cd frontend && npm install")
            return False
        else:
            print("✓ Frontend dependencies available")
        
        return True
    
    def start_backend(self):
        """Start the backend server"""
        print("Starting backend server...")
        
        backend_dir = Path("backend")
        if not backend_dir.exists():
            print("✗ Backend directory not found")
            return False
        
        # Check if virtual environment exists
        venv_path = backend_dir / "venv"
        if not venv_path.exists():
            print("✗ Virtual environment not found. Please run setup.py first")
            return False
        
        # Determine Python executable
        if os.name == 'nt':  # Windows
            python_exe = venv_path / "Scripts" / "python.exe"
        else:  # Unix-like
            python_exe = venv_path / "bin" / "python"
        
        if not python_exe.exists():
            print(f"✗ Python executable not found at {python_exe}")
            return False
        
        try:
            # Start backend with standalone configuration
            self.backend_process = subprocess.Popen(
                [str(python_exe), "-m", "uvicorn", "app.main_standalone:app", 
                 "--reload", "--host", "0.0.0.0", "--port", "8000"],
                cwd=backend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Start a thread to monitor backend output
            def monitor_backend():
                for line in iter(self.backend_process.stdout.readline, ''):
                    if self.running:
                        print(f"[BACKEND] {line.strip()}")
                    else:
                        break
            
            backend_thread = threading.Thread(target=monitor_backend, daemon=True)
            backend_thread.start()
            
            # Wait a moment to see if backend starts successfully
            time.sleep(3)
            if self.backend_process.poll() is None:
                print("✓ Backend server started successfully")
                return True
            else:
                print("✗ Backend server failed to start")
                return False
                
        except Exception as e:
            print(f"✗ Error starting backend: {e}")
            return False
    
    def start_frontend(self):
        """Start the frontend server"""
        print("Starting frontend server...")
        
        frontend_dir = Path("frontend")
        if not frontend_dir.exists():
            print("✗ Frontend directory not found")
            return False
        
        try:
            # Start frontend
            self.frontend_process = subprocess.Popen(
                ["npm", "start"],
                cwd=frontend_dir,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                universal_newlines=True,
                bufsize=1
            )
            
            # Start a thread to monitor frontend output
            def monitor_frontend():
                for line in iter(self.frontend_process.stdout.readline, ''):
                    if self.running:
                        print(f"[FRONTEND] {line.strip()}")
                    else:
                        break
            
            frontend_thread = threading.Thread(target=monitor_frontend, daemon=True)
            frontend_thread.start()
            
            # Wait a moment to see if frontend starts successfully
            time.sleep(5)
            if self.frontend_process.poll() is None:
                print("✓ Frontend server started successfully")
                return True
            else:
                print("✗ Frontend server failed to start")
                return False
                
        except Exception as e:
            print(f"✗ Error starting frontend: {e}")
            return False
    
    def stop_services(self):
        """Stop all services"""
        print("\nStopping services...")
        self.running = False
        
        if self.backend_process:
            self.backend_process.terminate()
            try:
                self.backend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.backend_process.kill()
            print("✓ Backend stopped")
        
        if self.frontend_process:
            self.frontend_process.terminate()
            try:
                self.frontend_process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.frontend_process.kill()
            print("✓ Frontend stopped")
    
    def signal_handler(self, signum, frame):
        """Handle interrupt signals"""
        print(f"\nReceived signal {signum}")
        self.stop_services()
        sys.exit(0)
    
    def run(self):
        """Main run method"""
        print("ANPR System - Standalone Mode")
        print("=" * 40)
        
        # Set up signal handlers
        signal.signal(signal.SIGINT, self.signal_handler)
        signal.signal(signal.SIGTERM, self.signal_handler)
        
        # Check dependencies
        if not self.check_dependencies():
            print("\n✗ Dependency check failed. Please fix the issues above.")
            return False
        
        print("\n✓ All dependencies available")
        
        # Start backend
        if not self.start_backend():
            print("\n✗ Failed to start backend")
            return False
        
        # Wait a moment for backend to fully start
        time.sleep(2)
        
        # Start frontend
        if not self.start_frontend():
            print("\n✗ Failed to start frontend")
            self.stop_services()
            return False
        
        print("\n" + "=" * 50)
        print("ANPR System is running!")
        print("=" * 50)
        print("Frontend: http://localhost:3000")
        print("Backend API: http://localhost:8000")
        print("API Documentation: http://localhost:8000/docs")
        print("\nPress Ctrl+C to stop all services")
        print("=" * 50)
        
        try:
            # Keep the main thread alive
            while self.running:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
        finally:
            self.stop_services()
        
        return True

def main():
    """Main function"""
    anpr = ANPRStandalone()
    success = anpr.run()
    sys.exit(0 if success else 1)

if __name__ == "__main__":
    main()
