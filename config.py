"""AgriVision AI - Application Configuration"""
import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY', 'agrivision-dev-secret-key-change-in-production')
    DATABASE_PATH = os.path.join(BASE_DIR, 'database', 'agrivision.db')
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    REPORTS_FOLDER = os.path.join(BASE_DIR, 'reports')
    MODEL_PATH = os.path.join(BASE_DIR, 'models', 'crop_disease_model.keras')
    LOG_FILE = os.path.join(BASE_DIR, 'logs', 'agrivision.log')

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    SESSION_PERMANENT = True
    PERMANENT_SESSION_LIFETIME = timedelta(days=7)

    # Weather API (OpenWeatherMap)
    WEATHER_API_KEY = os.environ.get('WEATHER_API_KEY', '')
    WEATHER_API_URL = 'https://api.openweathermap.org/data/2.5/weather'

    # Admin credentials (override via env in production)
    ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL', 'admin@agrivision.ai')
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', 'Admin@123')

    # Image processing
    IMAGE_SIZE = (224, 224)
    MAX_IMAGE_DIMENSION = 1024

    # MongoDB
    MONGO_URI = os.environ.get('MONGO_URI', 'mongodb://localhost:27017/')
    MONGO_DB_NAME = os.environ.get('MONGO_DB_NAME', 'agrivision')

    # Supported crops (fallback if MongoDB unavailable)
    SUPPORTED_CROPS = [
        'Tomato', 'Potato', 'Corn', 'Pepper',
        'Apple', 'Grape', 'Rice', 'Cotton'
    ]

    # Project author
    DEVELOPER_NAME = 'Tharun'
