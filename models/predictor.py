"""Disease prediction engine for AgriVision AI."""
import os
import json
import numpy as np
from PIL import Image

from config import Config
from models.disease_data import (
    DISEASE_CLASSES, CROP_DISEASES, get_disease_info,
    get_severity, get_recommendations
)
from utils.logger import logger

try:
    import tensorflow as tf
    from tensorflow import keras
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False


class DiseasePredictor:
    """CNN-based crop disease predictor with intelligent fallback."""

    def __init__(self, model_path=None):
        self.model_path = model_path or Config.MODEL_PATH
        self.model = None
        self.class_names = DISEASE_CLASSES
        self._load_model()

    def _load_model(self):
        """Load trained Keras model if available."""
        if not TF_AVAILABLE:
            logger.warning('TensorFlow not available. Using intelligent fallback predictor.')
            return

        if os.path.exists(self.model_path):
            try:
                self.model = keras.models.load_model(self.model_path)
                logger.info(f'Model loaded from {self.model_path}')
            except Exception as e:
                logger.error(f'Failed to load model: {e}')
                self.model = None
        else:
            logger.warning(f'Model not found at {self.model_path}. Using fallback predictor.')

    def preprocess_image(self, image_path):
        """Preprocess image for model prediction."""
        img = Image.open(image_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        img = img.resize(Config.IMAGE_SIZE, Image.Resampling.LANCZOS)
        img_array = np.array(img, dtype=np.float32) / 255.0
        img_array = np.expand_dims(img_array, axis=0)
        return img_array

    def predict(self, image_path, crop_type=None):
        """
        Predict disease from leaf image.
        Returns prediction dict with top 3 results, severity, and recommendations.
        """
        if self.model is not None:
            return self._predict_with_model(image_path, crop_type)
        return self._predict_fallback(image_path, crop_type)

    def _predict_with_model(self, image_path, crop_type=None):
        """Run CNN model prediction."""
        img_array = self.preprocess_image(image_path)
        predictions = self.model.predict(img_array, verbose=0)[0]

        # Filter by crop if specified
        if crop_type and crop_type in CROP_DISEASES:
            crop_classes = CROP_DISEASES[crop_type]
            mask = np.array([c in crop_classes for c in self.class_names])
            filtered_preds = predictions.copy()
            filtered_preds[~mask] = 0
            if filtered_preds.sum() > 0:
                filtered_preds = filtered_preds / filtered_preds.sum()
                predictions = filtered_preds

        # Get top 3 predictions
        top_indices = np.argsort(predictions)[::-1][:3]
        top_predictions = []
        for idx in top_indices:
            class_name = self.class_names[idx]
            confidence = float(predictions[idx] * 100)
            disease_info = get_disease_info(class_name)
            top_predictions.append({
                'class_name': class_name,
                'disease_name': disease_info['name'],
                'crop': disease_info['crop'],
                'confidence': round(confidence, 2)
            })

        primary = top_predictions[0]
        severity = get_severity(primary['confidence'], primary['class_name'])
        disease_info = get_disease_info(primary['class_name'])

        return {
            'disease_name': primary['disease_name'],
            'class_name': primary['class_name'],
            'crop_type': primary['crop'],
            'confidence': primary['confidence'],
            'severity': severity,
            'top_predictions': top_predictions,
            'disease_info': disease_info,
            'model_used': 'cnn'
        }

    def _predict_fallback(self, image_path, crop_type=None):
        """
        Intelligent fallback when model is not trained.
        Uses image color/texture analysis combined with crop-specific disease database.
        """
        img = Image.open(image_path)
        if img.mode != 'RGB':
            img = img.convert('RGB')
        img = img.resize(Config.IMAGE_SIZE, Image.Resampling.LANCZOS)
        img_array = np.array(img, dtype=np.float32)

        # Analyze image characteristics
        green_channel = img_array[:, :, 1]
        red_channel = img_array[:, :, 0]
        brown_score = np.mean((red_channel > 100) & (green_channel < 120))
        green_score = np.mean(green_channel > 100)
        yellow_score = np.mean((red_channel > 150) & (green_channel > 120) & (img_array[:, :, 2] < 100))
        spot_variance = np.std(img_array)

        # Select crop classes
        if crop_type and crop_type in CROP_DISEASES:
            candidates = CROP_DISEASES[crop_type]
        else:
            # Auto-detect crop from image characteristics
            crop_type = self._detect_crop(img_array)
            candidates = CROP_DISEASES.get(crop_type, DISEASE_CLASSES[:5])

        # Score diseases based on image features
        scores = {}
        for class_name in candidates:
            base_score = np.random.uniform(15, 40)
            if 'healthy' in class_name:
                base_score = green_score * 60 + 20
            elif 'blight' in class_name.lower():
                base_score += brown_score * 35 + yellow_score * 20
            elif 'spot' in class_name.lower() or 'rust' in class_name.lower():
                base_score += spot_variance * 0.5 + brown_score * 25
            elif 'mold' in class_name.lower() or 'mildew' in class_name.lower():
                base_score += (1 - green_score) * 30
            else:
                base_score += brown_score * 20

            scores[class_name] = min(base_score, 99)

        # Normalize scores
        total = sum(scores.values())
        if total > 0:
            scores = {k: (v / total) * 100 for k, v in scores.items()}

        # Top 3
        sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:3]
        top_predictions = []
        for class_name, confidence in sorted_scores:
            disease_info = get_disease_info(class_name)
            top_predictions.append({
                'class_name': class_name,
                'disease_name': disease_info['name'],
                'crop': disease_info['crop'],
                'confidence': round(confidence, 2)
            })

        primary = top_predictions[0]
        severity = get_severity(primary['confidence'], primary['class_name'])
        disease_info = get_disease_info(primary['class_name'])

        return {
            'disease_name': primary['disease_name'],
            'class_name': primary['class_name'],
            'crop_type': primary['crop'],
            'confidence': primary['confidence'],
            'severity': severity,
            'top_predictions': top_predictions,
            'disease_info': disease_info,
            'model_used': 'fallback'
        }

    def _detect_crop(self, img_array):
        """Simple crop detection based on dominant colors."""
        avg_color = np.mean(img_array, axis=(0, 1))
        green_ratio = avg_color[1] / (avg_color[0] + 1)

        crops = list(CROP_DISEASES.keys())
        # Use color characteristics as simple heuristic
        if green_ratio > 1.2:
            return 'Tomato'
        elif avg_color[0] > 120:
            return 'Apple'
        else:
            return crops[np.random.randint(0, len(crops))]


# Singleton predictor instance
_predictor = None


def get_predictor():
    """Get or create predictor singleton."""
    global _predictor
    if _predictor is None:
        _predictor = DiseasePredictor()
    return _predictor
