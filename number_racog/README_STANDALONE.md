# ANPR System - Standalone Setup

This guide will help you run the ANPR (Automatic Number Plate Recognition) system without Docker dependencies.

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 18+
- Git

### Installation

1. **Clone and setup the project:**
   ```bash
   git clone <repository-url>
   cd anpr-system
   python setup.py
   ```

2. **Start the system:**
   ```bash
   python start_standalone.py
   ```

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## 📋 What's Included

### Backend Features
- ✅ FastAPI web framework
- ✅ SQLite database (no PostgreSQL required)
- ✅ In-memory caching (no Redis required)
- ✅ Mock AI detection (for testing)
- ✅ File upload handling
- ✅ RESTful API endpoints
- ✅ WebSocket support

### Frontend Features
- ✅ React 18 with TypeScript
- ✅ Material-UI components
- ✅ File upload interface
- ✅ Dashboard with analytics
- ✅ Real-time updates

### AI/ML Features
- ✅ Mock license plate detection
- ✅ Mock OCR text recognition
- ✅ Configurable confidence thresholds
- ✅ Multiple image format support

## 🔧 Configuration

### Backend Configuration
The backend uses SQLite by default and doesn't require external databases. Configuration is in:
- `backend/app/core/config_standalone.py`
- `backend/.env` (created automatically)

### Frontend Configuration
The frontend connects to the backend API. Configuration is in:
- `frontend/.env` (created automatically)

## 📁 Project Structure

```
anpr-system/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── core/
│   │   │   ├── config_standalone.py    # Standalone config
│   │   │   └── database_standalone.py  # SQLite setup
│   │   ├── ai/
│   │   │   └── mock_detector.py        # Mock AI for testing
│   │   └── main_standalone.py          # Standalone entry point
│   ├── requirements_standalone.txt     # Lightweight dependencies
│   └── venv/                          # Python virtual environment
├── frontend/                   # React frontend
│   ├── src/
│   └── node_modules/          # Node.js dependencies
├── setup.py                   # Setup script
├── start_standalone.py        # Startup script
└── README_STANDALONE.md       # This file
```

## 🛠️ Manual Setup (Alternative)

If the automated setup doesn't work, you can set up manually:

### Backend Setup
```bash
cd backend
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Unix/Mac:
source venv/bin/activate

pip install -r requirements_standalone.txt
python -m uvicorn app.main_standalone:app --reload
```

### Frontend Setup
```bash
cd frontend
npm install
npm start
```

## 🧪 Testing the System

1. **Upload an image:**
   - Go to http://localhost:3000
   - Use the file upload interface
   - Upload any image file

2. **View results:**
   - Check the dashboard for detected plates
   - View API responses at http://localhost:8000/docs

3. **Mock detection:**
   - The system uses mock AI that generates random license plate detections
   - Perfect for testing the UI and API without heavy ML dependencies

## 🔄 Switching to Full AI Mode

To use real AI detection instead of mock detection:

1. **Install full requirements:**
   ```bash
   cd backend
   pip install -r requirements.txt  # Full requirements with heavy ML libraries
   ```

2. **Update configuration:**
   - Modify `backend/app/core/config_standalone.py`
   - Set `USE_MOCK_AI = False`

3. **Download AI models:**
   - Place YOLO model in `backend/ai-models/`
   - Update model paths in configuration

## 🐛 Troubleshooting

### Common Issues

1. **Port already in use:**
   - Backend (8000): Change port in `start_standalone.py`
   - Frontend (3000): Change port in `frontend/package.json`

2. **Python dependencies:**
   - Ensure virtual environment is activated
   - Try: `pip install --upgrade pip`

3. **Node.js dependencies:**
   - Try: `npm install --force`
   - Clear cache: `npm cache clean --force`

4. **Permission errors:**
   - On Unix/Mac: `chmod +x start_standalone.py`
   - On Windows: Run as administrator if needed

### Logs
- Backend logs: Check console output
- Frontend logs: Check browser developer tools
- Database: SQLite file at `backend/anpr.db`

## 📊 Performance Notes

- **SQLite**: Suitable for development and small deployments
- **In-memory cache**: Data is lost on restart
- **Mock AI**: Very fast, no GPU required
- **File storage**: Local filesystem only

## 🔒 Security Notes

- Default secret keys are used (change for production)
- CORS is configured for localhost only
- No authentication by default (add as needed)

## 🚀 Production Deployment

For production deployment:

1. **Use PostgreSQL/Redis:**
   - Update database configuration
   - Set up proper caching

2. **Add authentication:**
   - Implement user management
   - Add JWT tokens

3. **Use real AI models:**
   - Download trained models
   - Configure GPU support

4. **Add monitoring:**
   - Set up logging
   - Add health checks

## 📞 Support

For issues with the standalone setup:
1. Check the troubleshooting section
2. Review console logs
3. Ensure all dependencies are installed
4. Try the manual setup process
