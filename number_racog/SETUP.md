# ANPR System Setup Guide

This guide will help you set up and run the Automatic Number Plate Recognition (ANPR) system.

## Prerequisites

- Docker and Docker Compose
- Git
- At least 4GB RAM
- 10GB free disk space

## Quick Start with Docker

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd anpr-system
   ```

2. **Start the system**
   ```bash
   docker-compose up -d
   ```

3. **Access the application**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Manual Setup (Development)

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Set up database**
   ```bash
   # Install PostgreSQL and create database
   createdb anpr_db
   ```

6. **Run database migrations**
   ```bash
   # The database tables will be created automatically on first run
   ```

7. **Start the backend**
   ```bash
   uvicorn app.main:app --reload
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

4. **Start the frontend**
   ```bash
   npm start
   ```

## Configuration

### Environment Variables

#### Backend (.env)
```env
DATABASE_URL=postgresql://user:password@localhost:5432/anpr_db
REDIS_URL=redis://localhost:6379
SECRET_KEY=your-secret-key
UPLOAD_DIR=./uploads
MODEL_PATH=./ai-models
```

#### Frontend (.env)
```env
REACT_APP_API_URL=http://localhost:8000
REACT_APP_WS_URL=ws://localhost:8000/ws
```

### AI Models

The system uses YOLO for license plate detection and EasyOCR for text recognition. Models will be downloaded automatically on first run.

## Usage

### 1. User Registration/Login
- Access the frontend at http://localhost:3000
- Register a new account or use existing credentials
- Login to access the dashboard

### 2. Upload and Process Images
- Navigate to the Upload page
- Drag and drop images or click to select files
- Supported formats: JPG, PNG, BMP, TIFF
- View results in the Plates page

### 3. Process Videos
- Upload video files (MP4, AVI, MOV)
- System will process frames and detect plates
- Monitor progress in the Jobs page

### 4. View Analytics
- Check the Analytics page for processing statistics
- View confidence distributions and performance metrics
- Export data in CSV format

## API Usage

### Authentication
```bash
# Login
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=your_username&password=your_password"
```

### Upload Image
```bash
curl -X POST "http://localhost:8000/api/v1/upload/image" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -F "file=@image.jpg"
```

### Get Plates
```bash
curl -X GET "http://localhost:8000/api/v1/plates" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Troubleshooting

### Common Issues

1. **Port conflicts**
   - Ensure ports 3000, 8000, 5432, and 6379 are available
   - Modify docker-compose.yml if needed

2. **Database connection errors**
   - Check PostgreSQL is running
   - Verify database credentials in .env

3. **Model download issues**
   - Ensure internet connection for initial model download
   - Check disk space (models require ~1GB)

4. **Memory issues**
   - Increase Docker memory allocation
   - Reduce batch size in configuration

### Logs

- Backend logs: `docker-compose logs backend`
- Frontend logs: `docker-compose logs frontend`
- Database logs: `docker-compose logs postgres`

### Performance Optimization

1. **GPU Support** (Optional)
   - Install NVIDIA Docker runtime
   - Modify Dockerfile to use GPU-enabled PyTorch

2. **Database Optimization**
   - Add indexes for frequently queried columns
   - Configure connection pooling

3. **Caching**
   - Redis is configured for session storage
   - Consider adding application-level caching

## Security Considerations

1. **Change default secrets**
   - Update SECRET_KEY in production
   - Use strong database passwords

2. **Network security**
   - Use HTTPS in production
   - Configure firewall rules

3. **Data privacy**
   - Implement data retention policies
   - Consider encryption for sensitive data

## Production Deployment

1. **Use production Docker images**
2. **Set up SSL certificates**
3. **Configure backup strategies**
4. **Set up monitoring and alerting**
5. **Use environment-specific configurations**

## Support

For issues and questions:
- Check the logs for error messages
- Review the API documentation at /docs
- Create an issue in the repository

## License

This project is licensed under the MIT License.
