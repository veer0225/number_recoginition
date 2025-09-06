const express = require('express');
const cors = require('cors');
const multer = require('multer');
const path = require('path');
const fs = require('fs');

const app = express();
const PORT = 8000;

// Middleware
app.use(cors());
app.use(express.json());
app.use('/uploads', express.static('uploads'));

// Create uploads directory
if (!fs.existsSync('uploads')) {
    fs.mkdirSync('uploads');
}

// Multer configuration for file uploads
const storage = multer.diskStorage({
    destination: (req, file, cb) => {
        cb(null, 'uploads/');
    },
    filename: (req, file, cb) => {
        cb(null, Date.now() + '-' + file.originalname);
    }
});

const upload = multer({ storage: storage });

// Mock data
let plates = [
    {
        id: 1,
        plate_number: "ABC123",
        confidence: 0.95,
        country: "US",
        state: "CA",
        source_type: "image",
        source_file: "sample1.jpg",
        detected_at: new Date().toISOString(),
        created_at: new Date().toISOString(),
        is_verified: true,
        is_blacklisted: false
    },
    {
        id: 2,
        plate_number: "XYZ789",
        confidence: 0.87,
        country: "US",
        state: "NY",
        source_type: "video",
        source_file: "sample2.mp4",
        frame_number: 150,
        detected_at: new Date(Date.now() - 3600000).toISOString(),
        created_at: new Date(Date.now() - 3600000).toISOString(),
        is_verified: false,
        is_blacklisted: false
    }
];

let jobs = [
    {
        id: 1,
        name: "Sample Video Processing",
        description: "Processing sample video file",
        source_type: "video",
        total_files: 1,
        processed_files: 1,
        status: "completed",
        progress_percentage: 100,
        total_plates_detected: 2,
        successful_detections: 2,
        failed_detections: 0,
        created_at: new Date().toISOString(),
        completed_at: new Date().toISOString()
    }
];

// Routes
app.get('/', (req, res) => {
    res.json({ message: "ANPR Mock Backend API", version: "1.0.0" });
});

app.get('/health', (req, res) => {
    res.json({ status: "healthy", timestamp: new Date().toISOString() });
});

// Auth routes
app.post('/api/v1/auth/login', (req, res) => {
    const { username, password } = req.body;
    if (username && password) {
        res.json({
            access_token: "mock-jwt-token-" + Date.now(),
            token_type: "bearer",
            expires_in: 3600
        });
    } else {
        res.status(401).json({ detail: "Invalid credentials" });
    }
});

app.post('/api/v1/auth/register', (req, res) => {
    res.json({
        id: 1,
        username: req.body.username,
        email: req.body.email,
        full_name: req.body.full_name,
        is_active: true,
        is_superuser: false,
        created_at: new Date().toISOString()
    });
});

app.get('/api/v1/auth/me', (req, res) => {
    res.json({
        id: 1,
        username: "demo_user",
        email: "demo@example.com",
        full_name: "Demo User",
        is_active: true,
        is_superuser: false,
        created_at: new Date().toISOString()
    });
});

// Upload routes
app.post('/api/v1/upload/image', upload.single('file'), (req, res) => {
    if (!req.file) {
        return res.status(400).json({ detail: "No file uploaded" });
    }

    // Simulate processing time
    setTimeout(() => {
        const newPlate = {
            id: plates.length + 1,
            plate_number: "MOCK" + Math.floor(Math.random() * 1000),
            confidence: 0.8 + Math.random() * 0.2,
            country: "US",
            source_type: "image",
            source_file: req.file.filename,
            detected_at: new Date().toISOString(),
            created_at: new Date().toISOString(),
            is_verified: false,
            is_blacklisted: false
        };
        
        plates.push(newPlate);
        res.json([newPlate]);
    }, 2000);
});

app.post('/api/v1/upload/video', upload.single('file'), (req, res) => {
    if (!req.file) {
        return res.status(400).json({ detail: "No file uploaded" });
    }

    const newJob = {
        id: jobs.length + 1,
        name: `Video processing: ${req.file.originalname}`,
        description: `Processing video file ${req.file.originalname}`,
        source_type: "video",
        source_files: req.file.filename,
        total_files: 1,
        processed_files: 0,
        status: "processing",
        progress_percentage: 0,
        total_plates_detected: 0,
        successful_detections: 0,
        failed_detections: 0,
        created_at: new Date().toISOString()
    };
    
    jobs.push(newJob);
    res.json(newJob);
});

// Plates routes
app.get('/api/v1/plates', (req, res) => {
    const { skip = 0, limit = 100, search, min_confidence } = req.query;
    
    let filteredPlates = [...plates];
    
    if (search) {
        filteredPlates = filteredPlates.filter(plate => 
            plate.plate_number.toLowerCase().includes(search.toLowerCase())
        );
    }
    
    if (min_confidence) {
        filteredPlates = filteredPlates.filter(plate => 
            plate.confidence >= parseFloat(min_confidence)
        );
    }
    
    const paginatedPlates = filteredPlates.slice(
        parseInt(skip), 
        parseInt(skip) + parseInt(limit)
    );
    
    res.json(paginatedPlates);
});

app.get('/api/v1/plates/:id', (req, res) => {
    const plate = plates.find(p => p.id === parseInt(req.params.id));
    if (!plate) {
        return res.status(404).json({ detail: "Plate not found" });
    }
    res.json(plate);
});

// Jobs routes
app.get('/api/v1/jobs', (req, res) => {
    res.json(jobs);
});

app.get('/api/v1/jobs/:id', (req, res) => {
    const job = jobs.find(j => j.id === parseInt(req.params.id));
    if (!job) {
        return res.status(404).json({ detail: "Job not found" });
    }
    res.json(job);
});

// Analytics routes
app.get('/api/v1/analytics/dashboard', (req, res) => {
    res.json({
        overview: {
            total_plates: plates.length,
            plates_today: plates.filter(p => {
                const today = new Date().toDateString();
                return new Date(p.detected_at).toDateString() === today;
            }).length,
            total_jobs: jobs.length,
            active_jobs: jobs.filter(j => j.status === 'processing').length,
            average_confidence: plates.reduce((sum, p) => sum + p.confidence, 0) / plates.length || 0,
            success_rate: 95.5
        },
        recent_plates: plates.slice(-5).reverse(),
        recent_jobs: jobs.slice(-5).reverse()
    });
});

app.get('/api/v1/analytics/processing-stats', (req, res) => {
    const days = parseInt(req.query.days) || 7;
    const stats = [];
    
    for (let i = days - 1; i >= 0; i--) {
        const date = new Date();
        date.setDate(date.getDate() - i);
        const dateStr = date.toISOString().split('T')[0];
        
        const dayPlates = plates.filter(p => 
            p.detected_at.startsWith(dateStr)
        );
        
        stats.push({
            date: dateStr,
            count: dayPlates.length,
            avg_confidence: dayPlates.length > 0 ? 
                dayPlates.reduce((sum, p) => sum + p.confidence, 0) / dayPlates.length : 0
        });
    }
    
    res.json({
        daily_plates: stats,
        period_days: days
    });
});

// Start server
app.listen(PORT, () => {
    console.log(`🚀 ANPR Mock Backend running on http://localhost:${PORT}`);
    console.log(`📊 API Documentation: http://localhost:${PORT}/api/v1/`);
    console.log(`🔍 Health Check: http://localhost:${PORT}/health`);
});
