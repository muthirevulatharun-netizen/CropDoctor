"""MongoDB integration for AgriVision AI crop data."""
import os
import sys
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import Config

try:
    from pymongo import MongoClient, ASCENDING
    from pymongo.errors import ConnectionFailure
    PYMONGO_AVAILABLE = True
except ImportError:
    PYMONGO_AVAILABLE = False

_client = None
_db = None

CROPS_SEED_DATA = [
    {
        'name': 'Tomato',
        'scientific_name': 'Solanum lycopersicum',
        'description': 'Warm-season vegetable widely grown for fresh consumption and processing.',
        'common_diseases': ['Early Blight', 'Late Blight', 'Bacterial Spot', 'Leaf Mold'],
        'growing_season': 'Spring to Summer',
        'ideal_soil': 'Well-drained loamy soil, pH 6.0-6.8',
        'water_needs': 'Regular deep watering, 2-3 times per week',
        'icon': 'fa-seedling',
        'color': '#e63946',
    },
    {
        'name': 'Potato',
        'scientific_name': 'Solanum tuberosum',
        'description': 'Staple tuber crop grown in cool climates for food security worldwide.',
        'common_diseases': ['Early Blight', 'Late Blight', 'Black Scurf'],
        'growing_season': 'Spring to Early Summer',
        'ideal_soil': 'Sandy loam, pH 5.0-6.5',
        'water_needs': 'Consistent moisture, 1-2 inches per week',
        'icon': 'fa-carrot',
        'color': '#d4a373',
    },
    {
        'name': 'Corn',
        'scientific_name': 'Zea mays',
        'description': 'Major cereal crop used for food, feed, and industrial products.',
        'common_diseases': ['Common Rust', 'Northern Leaf Blight', 'Gray Leaf Spot'],
        'growing_season': 'Late Spring to Summer',
        'ideal_soil': 'Rich fertile soil, pH 5.8-7.0',
        'water_needs': 'High — critical during tasseling',
        'icon': 'fa-wheat-awn',
        'color': '#f4d35e',
    },
    {
        'name': 'Pepper',
        'scientific_name': 'Capsicum annuum',
        'description': 'Warm-season crop producing sweet and hot varieties.',
        'common_diseases': ['Bacterial Spot', 'Anthracnose', 'Powdery Mildew'],
        'growing_season': 'Spring to Fall',
        'ideal_soil': 'Well-drained soil, pH 6.0-6.8',
        'water_needs': 'Moderate, avoid waterlogging',
        'icon': 'fa-pepper-hot',
        'color': '#e76f51',
    },
    {
        'name': 'Apple',
        'scientific_name': 'Malus domestica',
        'description': 'Perennial fruit tree crop requiring cold winters for proper fruiting.',
        'common_diseases': ['Apple Scab', 'Black Rot', 'Cedar Apple Rust'],
        'growing_season': 'Spring bloom, Fall harvest',
        'ideal_soil': 'Loamy soil, pH 6.0-7.0',
        'water_needs': 'Regular irrigation during dry periods',
        'icon': 'fa-apple-whole',
        'color': '#c1121f',
    },
    {
        'name': 'Grape',
        'scientific_name': 'Vitis vinifera',
        'description': 'Vine crop grown for fresh fruit, wine, and raisins.',
        'common_diseases': ['Black Rot', 'Powdery Mildew', 'Downy Mildew'],
        'growing_season': 'Spring to Fall',
        'ideal_soil': 'Sandy to clay loam, pH 5.5-7.0',
        'water_needs': 'Moderate, reduce before harvest',
        'icon': 'fa-wine-glass',
        'color': '#7b2cbf',
    },
    {
        'name': 'Rice',
        'scientific_name': 'Oryza sativa',
        'description': 'Staple cereal grain feeding over half the world population.',
        'common_diseases': ['Bacterial Blight', 'Brown Spot', 'Blast'],
        'growing_season': 'Monsoon / Wet season',
        'ideal_soil': 'Clay loam with good water retention',
        'water_needs': 'Flooded fields, 2-5cm standing water',
        'icon': 'fa-bowl-rice',
        'color': '#2a9d8f',
    },
    {
        'name': 'Cotton',
        'scientific_name': 'Gossypium hirsutum',
        'description': 'Fiber crop essential for textile industry worldwide.',
        'common_diseases': ['Bacterial Blight', 'Fusarium Wilt', 'Leaf Curl'],
        'growing_season': 'Spring to Fall',
        'ideal_soil': 'Deep black cotton soil, pH 5.8-8.0',
        'water_needs': 'Moderate, drought-sensitive at flowering',
        'icon': 'fa-cloud',
        'color': '#f8f9fa',
    },
]


def get_mongo_client():
    """Get or create MongoDB client."""
    global _client
    if not PYMONGO_AVAILABLE:
        return None
    if _client is None:
        try:
            _client = MongoClient(Config.MONGO_URI, serverSelectionTimeoutMS=5000)
            _client.admin.command('ping')
        except Exception:
            _client = None
    return _client


def get_mongo_db():
    """Get MongoDB database instance."""
    global _db
    client = get_mongo_client()
    if client is None:
        return None
    if _db is None:
        _db = client[Config.MONGO_DB_NAME]
    return _db


def is_mongo_connected():
    """Check if MongoDB is available."""
    return get_mongo_db() is not None


def init_mongo_crops():
    """Initialize crops collection and seed data."""
    db = get_mongo_db()
    if db is None:
        return False

    crops_col = db.crops
    crops_col.create_index([('name', ASCENDING)], unique=True)

    for crop in CROPS_SEED_DATA:
        crop['updated_at'] = datetime.utcnow()
        crops_col.update_one(
            {'name': crop['name']},
            {'$set': crop, '$setOnInsert': {'created_at': datetime.utcnow()}},
            upsert=True
        )
    return True


def get_all_crops():
    """Get all crops from MongoDB."""
    db = get_mongo_db()
    if db is None:
        return _fallback_crops()

    crops = list(db.crops.find({}, {'_id': 0}).sort('name', ASCENDING))
    return crops if crops else _fallback_crops()


def get_crop_by_name(name):
    """Get single crop by name."""
    db = get_mongo_db()
    if db is None:
        for crop in CROPS_SEED_DATA:
            if crop['name'].lower() == name.lower():
                return crop
        return None

    return db.crops.find_one({'name': {'$regex': f'^{name}$', '$options': 'i'}}, {'_id': 0})


def _fallback_crops():
    """Return seed data when MongoDB is unavailable."""
    return CROPS_SEED_DATA.copy()


if __name__ == '__main__':
    if init_mongo_crops():
        print(f'MongoDB crops seeded successfully in {Config.MONGO_DB_NAME}.')
        print(f'Total crops: {len(get_all_crops())}')
    else:
        print('MongoDB not connected. Install pymongo and ensure MongoDB is running.')
        print(f'Connection URI: {Config.MONGO_URI}')
