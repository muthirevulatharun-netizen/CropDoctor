# AgriVision AI — Crop Disease Detection System

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0-green.svg)
![TensorFlow](https://img.shields.io/badge/TensorFlow-2.15-orange.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

**AgriVision AI** is a full-stack, AI-powered web application that detects crop diseases from leaf images using deep learning. Built with Flask, TensorFlow/Keras, and SQLite, it provides instant disease diagnosis, treatment recommendations, weather alerts, and comprehensive analytics.

---

## Features

- **AI Disease Detection** — CNN-based image classification with confidence scores and top-3 predictions
- **8 Supported Crops** — Tomato, Potato, Corn, Pepper, Apple, Grape, Rice, Cotton
- **User Authentication** — Registration, login, password hashing, profile management
- **Dashboard Analytics** — Scan statistics, charts, weather integration
- **Disease Information** — Symptoms, causes, prevention, organic/chemical treatments
- **Prediction History** — Search, view, delete, export to CSV
- **PDF Reports** — Downloadable prediction reports
- **Admin Panel** — User management, system analytics, dataset management
- **Dark/Light Mode** — Modern responsive UI with animations
- **Camera Capture** — Mobile-friendly image capture support
- **Weather API** — Farming recommendations based on weather conditions

---

## Quick Start

### Prerequisites

- Python 3.11+
- pip
- (Optional) OpenWeatherMap API key for live weather data

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/agrivision-ai.git
cd agrivision-ai

# Create virtual environment
python -m venv venv

# Activate (Windows)
venv\Scripts\activate

# Activate (macOS/Linux)
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Initialize SQLite database
python database/init_db.py

# (Optional) Start MongoDB and seed crop data
# Install MongoDB locally, then:
pip install pymongo
python database/mongo_db.py

# Run the application
python app.py
```

Open **http://localhost:5000** in your browser.

### Default Admin Credentials

| Field    | Value                |
|----------|----------------------|
| Email    | admin@agrivision.ai  |
| Password | Admin@123            |

---

## Project Structure

```
agrivision-ai/
├── app.py                  # Main Flask application
├── config.py               # Configuration settings
├── wsgi.py                 # Production WSGI entry point
├── requirements.txt        # Python dependencies
├── Procfile                # Heroku/Render deployment
├── render.yaml             # Render deployment config
├── railway.json            # Railway deployment config
├── vercel.json             # Vercel frontend config
│
├── database/
│   └── init_db.py          # Database schema & initialization
│
├── models/
│   ├── cnn_model.py        # CNN architecture
│   ├── predictor.py        # Prediction engine
│   ├── train_model.py      # Model training script
│   └── disease_data.py     # Disease information database
│
├── utils/
│   ├── auth.py             # Authentication utilities
│   ├── validators.py       # Input validation & file upload
│   ├── weather_api.py        # Weather API integration
│   ├── report_generator.py # PDF & CSV report generation
│   └── logger.py           # Logging system
│
├── templates/              # HTML templates (Jinja2)
├── static/
│   ├── css/                # Stylesheets
│   └── js/                 # JavaScript files
│
├── uploads/                # User uploaded images
├── reports/                # Generated PDF reports
└── logs/                   # Application logs
```

---

## Training the AI Model

### 1. Download PlantVillage Dataset

```bash
# Option A: Kaggle
# Visit: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
# Download and extract to ./dataset/PlantVillage/

# Option B: Mendeley
# Visit: https://data.mendeley.com/datasets/tywbmkjr4c/1
```

Expected directory structure:
```
dataset/PlantVillage/
├── Tomato___Bacterial_spot/
│   ├── image001.JPG
│   └── ...
├── Tomato___Early_blight/
├── Potato___Late_blight/
└── ...
```

### 2. Train the Model

```bash
# Custom CNN (from scratch)
python models/train_model.py --data_dir ./dataset/PlantVillage --epochs 20

# Transfer Learning with MobileNetV2 (recommended)
python models/train_model.py --data_dir ./dataset/PlantVillage --transfer --epochs 15
```

The trained model is saved to `models/crop_disease_model.keras`.

> **Note:** Without a trained model, the app uses an intelligent fallback predictor based on image analysis for demonstration purposes.

---

## API Endpoints

### Authentication
| Method | Endpoint              | Description          |
|--------|-----------------------|----------------------|
| POST   | `/api/auth/register`  | Register new user    |
| POST   | `/api/auth/login`     | User login           |
| POST   | `/api/auth/logout`    | User logout          |

### Prediction
| Method | Endpoint              | Description          |
|--------|-----------------------|----------------------|
| POST   | `/api/predict`        | Upload image & predict |

### History
| Method | Endpoint                    | Description        |
|--------|-----------------------------|--------------------|
| GET    | `/api/history`              | Get prediction history |
| DELETE | `/api/history/<id>`         | Delete prediction  |
| GET    | `/api/history/export`       | Export CSV         |

### Reports
| Method | Endpoint                    | Description        |
|--------|-----------------------------|--------------------|
| GET    | `/api/report/<id>`          | Download PDF report |

### Admin
| Method | Endpoint                    | Description        |
|--------|-----------------------------|--------------------|
| GET    | `/api/admin/users`          | List all users     |
| DELETE | `/api/admin/users/<id>`     | Delete user        |
| GET    | `/api/admin/stats`          | System statistics  |

### Weather
| Method | Endpoint              | Description          |
|--------|-----------------------|----------------------|
| GET    | `/api/weather?city=X` | Get weather data     |

---

## Deployment

### Render

1. Push code to GitHub
2. Create new Web Service on [Render](https://render.com)
3. Connect your repository
4. Set environment variables:
   - `SECRET_KEY` — Random secret string
   - `WEATHER_API_KEY` — (Optional) OpenWeatherMap key
5. Build command: `pip install -r requirements.txt`
6. Start command: `gunicorn wsgi:app --bind 0.0.0.0:$PORT --workers 2 --timeout 120`

Or use the included `render.yaml` for one-click deploy.

### Railway

1. Push code to GitHub
2. Create new project on [Railway](https://railway.app)
3. Deploy from GitHub repo
4. Railway auto-detects `railway.json` configuration
5. Set environment variables in Railway dashboard

### Vercel (Frontend Static Assets)

Vercel can serve static frontend assets. Update `vercel.json` with your backend URL:

```json
{
  "routes": [
    { "src": "/(.*)", "dest": "https://your-backend.onrender.com/$1" }
  ]
}
```

Deploy: `vercel --prod`

### GitHub

```bash
git init
git add .
git commit -m "Initial commit: AgriVision AI"
git remote add origin https://github.com/yourusername/agrivision-ai.git
git push -u origin main
```

---

## Environment Variables

| Variable          | Required | Description                    |
|-------------------|----------|--------------------------------|
| `SECRET_KEY`      | Yes      | Flask session secret key       |
| `WEATHER_API_KEY` | No       | OpenWeatherMap API key         |
| `ADMIN_EMAIL`     | No       | Admin email (default provided) |
| `ADMIN_PASSWORD`  | No       | Admin password (default provided) |
| `MONGO_URI`       | No       | MongoDB connection string         |
| `MONGO_DB_NAME`   | No       | MongoDB database name (agrivision)|

---

## Tech Stack

| Layer      | Technology                        |
|------------|-----------------------------------|
| Frontend   | HTML5, CSS3, JavaScript, Chart.js |
| Backend    | Python Flask                      |
| AI/ML      | TensorFlow/Keras CNN              |
| Database   | SQLite                            |
| Reports    | ReportLab (PDF), CSV export       |
| Deployment | Gunicorn, Render, Railway         |

---

## Security

- Password hashing with PBKDF2-SHA256
- Secure file upload with type validation and image compression
- Input sanitization on all user inputs
- Session-based authentication with role-based access
- File size limits (16MB max)
- SQL injection prevention via parameterized queries

---

## License

MIT License — Free for personal and commercial use.

---

## MongoDB Crop Database

Crop metadata is stored in MongoDB (`agrivision.crops` collection):

```bash
# Start MongoDB (local)
mongod

# Seed crops
python database/mongo_db.py
```

| Method | Endpoint              | Description              |
|--------|-----------------------|--------------------------|
| GET    | `/api/crops`          | List all crops (MongoDB) |
| GET    | `/api/crops/<name>`   | Get crop details         |

Set `MONGO_URI` and `MONGO_DB_NAME` environment variables for production.

## Author

**Done by Tharun**

Built for showcasing on resumes, LinkedIn, and internship applications.

**AgriVision AI** — *Smarter Farming, Healthier Crops*
