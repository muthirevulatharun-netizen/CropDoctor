"""Database initialization and schema for AgriVision AI."""
import sqlite3
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config


SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    full_name TEXT,
    phone TEXT,
    location TEXT,
    role TEXT DEFAULT 'user',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS predictions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    image_path TEXT NOT NULL,
    crop_type TEXT,
    disease_name TEXT NOT NULL,
    class_name TEXT,
    confidence REAL NOT NULL,
    severity TEXT,
    top_predictions TEXT,
    weather_data TEXT,
    recommendations TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS farming_tips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    crop_type TEXT NOT NULL,
    title TEXT NOT NULL,
    content TEXT NOT NULL,
    category TEXT DEFAULT 'general',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS system_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    action TEXT NOT NULL,
    details TEXT,
    ip_address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_predictions_user ON predictions(user_id);
CREATE INDEX IF NOT EXISTS idx_predictions_date ON predictions(created_at);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
"""


def get_db():
    """Get database connection with row factory."""
    os.makedirs(os.path.dirname(Config.DATABASE_PATH), exist_ok=True)
    conn = sqlite3.connect(Config.DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute('PRAGMA foreign_keys = ON')
    return conn


def init_database():
    """Initialize database schema and seed default data."""
    conn = get_db()
    conn.executescript(SCHEMA)
    conn.commit()

    # Seed farming tips if empty
    count = conn.execute('SELECT COUNT(*) FROM farming_tips').fetchone()[0]
    if count == 0:
        seed_farming_tips(conn)

    conn.close()


def seed_farming_tips(conn):
    """Seed default farming tips for supported crops."""
    tips = [
        ('Tomato', 'Watering Schedule', 'Water tomatoes deeply 2-3 times per week. Avoid wetting leaves to prevent fungal diseases.', 'irrigation'),
        ('Tomato', 'Soil pH', 'Maintain soil pH between 6.0-6.8 for optimal tomato growth and disease resistance.', 'soil'),
        ('Potato', 'Crop Rotation', 'Rotate potatoes every 3-4 years to reduce soil-borne disease buildup.', 'prevention'),
        ('Potato', 'Hilling', 'Hill soil around potato plants to protect tubers from sunlight and reduce blight risk.', 'cultivation'),
        ('Corn', 'Spacing', 'Plant corn 12 inches apart in rows 30 inches apart for proper air circulation.', 'cultivation'),
        ('Corn', 'Nitrogen Management', 'Apply nitrogen in split doses during vegetative and reproductive stages.', 'fertilizer'),
        ('Pepper', 'Temperature Control', 'Peppers thrive at 70-85°F. Use shade cloth during extreme heat.', 'climate'),
        ('Apple', 'Pruning', 'Prune apple trees in late winter to improve air circulation and reduce scab.', 'prevention'),
        ('Grape', 'Canopy Management', 'Remove excess leaves to improve airflow and reduce powdery mildew.', 'prevention'),
        ('Rice', 'Water Management', 'Maintain 2-5cm standing water during vegetative stage, drain before harvest.', 'irrigation'),
        ('Cotton', 'Pest Monitoring', 'Scout fields weekly for bollworm and aphid infestations.', 'pest'),
        ('General', 'Disease Prevention', 'Inspect crops weekly. Remove infected plant material immediately.', 'prevention'),
        ('General', 'Organic Practices', 'Use compost and organic mulch to boost soil health and plant immunity.', 'organic'),
    ]
    conn.executemany(
        'INSERT INTO farming_tips (crop_type, title, content, category) VALUES (?, ?, ?, ?)',
        tips
    )
    conn.commit()


if __name__ == '__main__':
    init_database()
    print('Database initialized successfully.')
