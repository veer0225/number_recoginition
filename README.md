# Automatic Number Plate Recognition (ANPR) System

A comprehensive ANPR system built with modern technologies including FastAPI backend, React frontend, and AI-powered license plate recognition.

## 🚀 Features

- **Real-time License Plate Detection**: YOLO-based object detection
- **OCR Recognition**: Advanced character recognition with post-processing
- **Web Interface**: Modern React-based UI with drag-and-drop upload
- **Database Management**: PostgreSQL with comprehensive data storage
- **API Endpoints**: RESTful API for all operations
- **Video Processing**: Real-time video stream processing
- **Multi-format Support**: Images, videos, and live camera feeds
- **Data Export**: CSV/JSON export functionality
- **User Management**: Authentication and authorization
- **Analytics Dashboard**: Processing statistics and insights

## 🏗️ Architecture

```
anpr-system/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/            # API routes
│   │   ├── core/           # Core configurations
│   │   ├── models/         # Database models
│   │   ├── services/       # Business logic
│   │   ├── ai/             # AI/ML components
│   │   └── utils/          # Utility functions
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── pages/          # Page components
│   │   ├── services/       # API services
│   │   └── utils/          # Frontend utilities
│   ├── package.json
│   └── Dockerfile
├── ai-models/              # AI model files
├── docker-compose.yml      # Docker orchestration
└── docs/                   # Documentation
```

## 🛠️ Technologies Used

### Backend
- **FastAPI**: Modern Python web framework
- **PostgreSQL**: Primary database
- **Redis**: Caching and session management
- **OpenCV**: Computer vision processing
- **YOLO**: Object detection
- **EasyOCR**: OCR engine
- **Pydantic**: Data validation
- **SQLAlchemy**: ORM
- **Celery**: Background task processing

### Frontend
- **React 18**: Modern UI framework
- **TypeScript**: Type-safe JavaScript
- **Material-UI**: Component library
- **Axios**: HTTP client
- **React Query**: Data fetching
- **React Router**: Navigation
- **Chart.js**: Data visualization

### AI/ML
- **YOLOv8**: License plate detection
- **EasyOCR**: Character recognition
- **OpenCV**: Image processing
- **NumPy**: Numerical computing
- **PIL**: Image manipulation

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Python 3.9+
- Node.js 18+
- PostgreSQL 14+

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd anpr-system
```

2. **Start with Docker Compose**
```bash
docker-compose up -d
```

3. **Or run locally**

**Backend Setup:**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend Setup:**
```bash
cd frontend
npm install
npm start
```

4. **Access the application**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Documentation: http://localhost:8000/docs

## 📖 Usage

1. **Upload Images**: Drag and drop images or use the file picker
2. **Process Videos**: Upload video files for batch processing
3. **Live Camera**: Use webcam for real-time processing
4. **View Results**: Check the dashboard for processing results
5. **Export Data**: Download results in CSV or JSON format

## 🔧 Configuration

### Environment Variables

Create `.env` files in both backend and frontend directories:

**Backend (.env):**
```env
DATABASE_URL=postgresql://user:password@localhost/anpr_db
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key
UPLOAD_DIR=./uploads
MODEL_PATH=./ai-models
```

**Frontend (.env):**
```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_WS_URL=ws://localhost:8000/ws
```

## 📊 API Endpoints

- `POST /api/upload/image` - Upload and process image
- `POST /api/upload/video` - Upload and process video
- `GET /api/plates` - Get all recognized plates
- `GET /api/plates/{id}` - Get specific plate details
- `DELETE /api/plates/{id}` - Delete plate record
- `GET /api/analytics` - Get processing analytics
- `WS /ws` - WebSocket for real-time updates

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request



## 🔮 Roadmap

- [ ] Mobile app development
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
- [ ] Cloud deployment guides
- [ ] Performance optimization
- [ ] Additional OCR engines
