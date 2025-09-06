# ANPR System - Manual Setup Steps

Follow these steps to manually set up and run the ANPR system without Docker.

## Prerequisites Installation

### Step 1: Install Python 3.9+

1. **Download Python:**
   - Go to https://www.python.org/downloads/
   - Download Python 3.9 or newer for Windows
   - Choose the latest stable version

2. **Install Python:**
   - Run the downloaded installer
   - **IMPORTANT:** Check "Add Python to PATH" during installation
   - Choose "Install Now" or "Customize installation"
   - Complete the installation

3. **Verify Python installation:**
   ```cmd
   python --version
   ```
   Should show Python 3.9.x or higher

### Step 2: Install Node.js 18+

1. **Download Node.js:**
   - Go to https://nodejs.org/
   - Download the LTS version (18.x or higher)
   - Choose the Windows installer (.msi)

2. **Install Node.js:**
   - Run the downloaded installer
   - Follow the installation wizard
   - Accept all default settings

3. **Verify Node.js installation:**
   ```cmd
   node --version
   npm --version
   ```
   Should show Node.js 18.x+ and npm version

## Project Setup

### Step 3: Set up Backend

1. **Navigate to backend directory:**
   ```cmd
   cd backend
   ```

2. **Create Python virtual environment:**
   ```cmd
   python -m venv venv
   ```

3. **Activate virtual environment:**
   ```cmd
   venv\Scripts\activate
   ```
   You should see `(venv)` in your command prompt

4. **Upgrade pip:**
   ```cmd
   python -m pip install --upgrade pip
   ```

5. **Install Python dependencies:**
   ```cmd
   pip install -r requirements_standalone.txt
   ```

6. **Create necessary directories:**
   ```cmd
   mkdir uploads
   mkdir ai-models
   mkdir logs
   ```

7. **Create .env file:**
   ```cmd
   copy env.example .env
   ```

8. **Deactivate virtual environment:**
   ```cmd
   deactivate
   ```

### Step 4: Set up Frontend

1. **Navigate to frontend directory:**
   ```cmd
   cd ..\frontend
   ```

2. **Install Node.js dependencies:**
   ```cmd
   npm install
   ```

3. **Create .env file:**
   ```cmd
   copy env.example .env
   ```

4. **Go back to project root:**
   ```cmd
   cd ..
   ```

## Running the Application

### Step 5: Start Backend Server

1. **Open first command prompt/terminal:**
   ```cmd
   cd backend
   venv\Scripts\activate
   python -m uvicorn app.main_standalone:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Wait for backend to start:**
   - You should see: "Uvicorn running on http://0.0.0.0:8000"
   - Keep this terminal open

### Step 6: Start Frontend Server

1. **Open second command prompt/terminal:**
   ```cmd
   cd frontend
   npm start
   ```

2. **Wait for frontend to start:**
   - Browser should automatically open to http://localhost:3000
   - If not, manually open http://localhost:3000
   - Keep this terminal open

## Accessing the Application

### Step 7: Use the Application

1. **Frontend Interface:**
   - URL: http://localhost:3000
   - Upload images using the file upload interface
   - View detected license plates in the dashboard

2. **Backend API:**
   - URL: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Health Check: http://localhost:8000/health

3. **Test the System:**
   - Upload any image file (JPG, PNG, etc.)
   - The system will use mock AI to generate random license plate detections
   - Check the dashboard for results

## Troubleshooting

### Common Issues and Solutions

1. **Python not found:**
   - Make sure Python is added to PATH
   - Restart command prompt after Python installation
   - Try `python3` instead of `python`

2. **Node.js not found:**
   - Make sure Node.js is added to PATH
   - Restart command prompt after Node.js installation

3. **Port already in use:**
   - Backend (8000): Change port in the uvicorn command
   - Frontend (3000): Change port in package.json or use different terminal

4. **Virtual environment issues:**
   - Make sure you're in the backend directory
   - Try: `python -m venv venv --clear` to recreate

5. **npm install fails:**
   - Try: `npm install --force`
   - Clear cache: `npm cache clean --force`
   - Delete node_modules and package-lock.json, then run `npm install`

6. **Backend fails to start:**
   - Check if all dependencies are installed: `pip list`
   - Make sure virtual environment is activated
   - Check for error messages in the terminal

### Alternative: Using the Automated Script

If you prefer, you can use the automated setup script after installing Python and Node.js:

1. **Run setup script:**
   ```cmd
   python setup.py
   ```

2. **Start the system:**
   ```cmd
   python start_standalone.py
   ```

## Stopping the Application

1. **Stop Frontend:**
   - In the frontend terminal, press `Ctrl+C`

2. **Stop Backend:**
   - In the backend terminal, press `Ctrl+C`

3. **Deactivate virtual environment:**
   ```cmd
   deactivate
   ```

## File Structure After Setup

```
number_racog/
├── backend/
│   ├── venv/                    # Python virtual environment
│   ├── uploads/                 # Uploaded files
│   ├── ai-models/              # AI model files
│   ├── logs/                   # Log files
│   ├── .env                    # Environment variables
│   └── anpr.db                 # SQLite database (created automatically)
├── frontend/
│   ├── node_modules/           # Node.js dependencies
│   └── .env                    # Environment variables
├── setup.py                    # Automated setup script
├── start_standalone.py         # Automated startup script
└── MANUAL_SETUP_STEPS.md       # This file
```

## What's Working

- ✅ **Backend**: FastAPI server with SQLite database
- ✅ **Frontend**: React application with Material-UI
- ✅ **Mock AI**: Generates random license plate detections
- ✅ **File Upload**: Handles image and video uploads
- ✅ **API**: RESTful endpoints for all operations
- ✅ **Database**: SQLite for data storage
- ✅ **No External Dependencies**: No PostgreSQL or Redis required

## Next Steps

1. **Test the system** by uploading images
2. **Explore the API** at http://localhost:8000/docs
3. **Customize the configuration** in the .env files
4. **Add real AI models** if needed (replace mock detector)

## Support

If you encounter issues:
1. Check the troubleshooting section above
2. Review terminal output for error messages
3. Ensure all prerequisites are installed correctly
4. Try the alternative automated setup method
