"""CNN model architecture for crop disease classification."""
import os
import numpy as np

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras import layers
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False

from models.disease_data import DISEASE_CLASSES
from config import Config


def build_cnn_model(num_classes=None, input_shape=(224, 224, 3)):
    """
    Build CNN model for plant disease classification.
    Architecture: 4 Conv blocks + Dense layers with dropout.
    """
    if not TF_AVAILABLE:
        raise ImportError('TensorFlow is required. Install with: pip install tensorflow')

    num_classes = num_classes or len(DISEASE_CLASSES)

    model = keras.Sequential([
        # Block 1
        layers.Input(shape=input_shape),
        layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(32, (3, 3), activation='relu', padding='same'),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 2
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(64, (3, 3), activation='relu', padding='same'),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 3
        layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(128, (3, 3), activation='relu', padding='same'),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Block 4
        layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
        layers.BatchNormalization(),
        layers.Conv2D(256, (3, 3), activation='relu', padding='same'),
        layers.MaxPooling2D((2, 2)),
        layers.Dropout(0.25),

        # Classifier
        layers.Flatten(),
        layers.Dense(512, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(256, activation='relu'),
        layers.Dropout(0.3),
        layers.Dense(num_classes, activation='softmax')
    ])

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.001),
        loss='categorical_crossentropy',
        metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=3, name='top3_accuracy')]
    )

    return model


def build_transfer_learning_model(num_classes=None, input_shape=(224, 224, 3)):
    """
    Build transfer learning model using MobileNetV2 backbone.
    Recommended for PlantVillage dataset training.
    """
    if not TF_AVAILABLE:
        raise ImportError('TensorFlow is required.')

    num_classes = num_classes or len(DISEASE_CLASSES)

    base_model = keras.applications.MobileNetV2(
        input_shape=input_shape,
        include_top=False,
        weights='imagenet'
    )
    base_model.trainable = False

    model = keras.Sequential([
        base_model,
        layers.GlobalAveragePooling2D(),
        layers.Dense(256, activation='relu'),
        layers.BatchNormalization(),
        layers.Dropout(0.5),
        layers.Dense(num_classes, activation='softmax')
    ])

    model.compile(
        optimizer=keras.optimizers.Adam(learning_rate=0.0001),
        loss='categorical_crossentropy',
        metrics=['accuracy', keras.metrics.TopKCategoricalAccuracy(k=3, name='top3_accuracy')]
    )

    return model


def create_demo_model():
    """Create and save a demo model with random weights for development."""
    if not TF_AVAILABLE:
        return None

    model = build_cnn_model()
    os.makedirs(os.path.dirname(Config.MODEL_PATH), exist_ok=True)
    model.save(Config.MODEL_PATH)
    return model
