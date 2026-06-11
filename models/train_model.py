"""
Training script for AgriVision AI crop disease classification model.

Dataset: PlantVillage Dataset
Download: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset
         or https://data.mendeley.com/datasets/tywbmkjr4c/1

Usage:
    python models/train_model.py --data_dir ./dataset/PlantVillage --epochs 20
    python models/train_model.py --data_dir ./dataset/PlantVillage --transfer --epochs 15
"""
import os
import sys
import argparse
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

try:
    import tensorflow as tf
    from tensorflow import keras
    from tensorflow.keras.preprocessing.image import ImageDataGenerator
    from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False
    print('ERROR: TensorFlow required. Run: pip install tensorflow')
    sys.exit(1)

from config import Config
from models.cnn_model import build_cnn_model, build_transfer_learning_model
from models.disease_data import DISEASE_CLASSES


def create_data_generators(data_dir, img_size=(224, 224), batch_size=32):
    """Create training and validation data generators with augmentation."""
    train_datagen = ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=30,
        width_shift_range=0.2,
        height_shift_range=0.2,
        shear_range=0.2,
        zoom_range=0.2,
        horizontal_flip=True,
        fill_mode='nearest',
        validation_split=0.2
    )

    train_generator = train_datagen.flow_from_directory(
        data_dir,
        target_size=img_size,
        batch_size=batch_size,
        class_mode='categorical',
        subset='training',
        shuffle=True
    )

    val_generator = train_datagen.flow_from_directory(
        data_dir,
        target_size=img_size,
        batch_size=batch_size,
        class_mode='categorical',
        subset='validation',
        shuffle=False
    )

    return train_generator, val_generator


def train(data_dir, epochs=20, batch_size=32, use_transfer_learning=False):
    """Train the crop disease classification model."""
    print('=' * 60)
    print('AgriVision AI - Model Training')
    print('=' * 60)

    if not os.path.exists(data_dir):
        print(f'\nERROR: Dataset directory not found: {data_dir}')
        print('\nTo download PlantVillage dataset:')
        print('1. Visit: https://www.kaggle.com/datasets/abdallahalidev/plantvillage-dataset')
        print('2. Download and extract to ./dataset/PlantVillage/')
        print('3. Expected structure: PlantVillage/Crop___Disease/image.jpg')
        sys.exit(1)

    print(f'\nDataset: {data_dir}')
    print(f'Epochs: {epochs}')
    print(f'Batch size: {batch_size}')
    print(f'Model: {"Transfer Learning (MobileNetV2)" if use_transfer_learning else "Custom CNN"}')

    train_gen, val_gen = create_data_generators(
        data_dir, Config.IMAGE_SIZE, batch_size
    )

    num_classes = train_gen.num_classes
    print(f'\nClasses found: {num_classes}')
    print(f'Training samples: {train_gen.samples}')
    print(f'Validation samples: {val_gen.samples}')

    # Build model
    if use_transfer_learning:
        model = build_transfer_learning_model(num_classes)
    else:
        model = build_cnn_model(num_classes)

    model.summary()

    # Callbacks
    os.makedirs(os.path.dirname(Config.MODEL_PATH), exist_ok=True)
    callbacks = [
        ModelCheckpoint(
            Config.MODEL_PATH,
            monitor='val_accuracy',
            save_best_only=True,
            verbose=1
        ),
        EarlyStopping(
            monitor='val_loss',
            patience=5,
            restore_best_weights=True,
            verbose=1
        ),
        ReduceLROnPlateau(
            monitor='val_loss',
            factor=0.5,
            patience=3,
            min_lr=1e-7,
            verbose=1
        )
    ]

    # Train
    print('\nStarting training...')
    history = model.fit(
        train_gen,
        epochs=epochs,
        validation_data=val_gen,
        callbacks=callbacks,
        verbose=1
    )

    # Save class mapping
    class_indices = train_gen.class_indices
    mapping_path = os.path.join(os.path.dirname(Config.MODEL_PATH), 'class_mapping.json')
    with open(mapping_path, 'w') as f:
        json.dump(class_indices, f, indent=2)

    # Final evaluation
    val_loss, val_acc, val_top3 = model.evaluate(val_gen, verbose=0)
    print('\n' + '=' * 60)
    print('Training Complete!')
    print(f'Validation Accuracy: {val_acc:.4f}')
    print(f'Validation Top-3 Accuracy: {val_top3:.4f}')
    print(f'Model saved to: {Config.MODEL_PATH}')
    print(f'Class mapping saved to: {mapping_path}')
    print('=' * 60)

    return history


def main():
    parser = argparse.ArgumentParser(description='Train AgriVision AI disease model')
    parser.add_argument('--data_dir', type=str, default='./dataset/PlantVillage',
                        help='Path to PlantVillage dataset directory')
    parser.add_argument('--epochs', type=int, default=20, help='Number of training epochs')
    parser.add_argument('--batch_size', type=int, default=32, help='Batch size')
    parser.add_argument('--transfer', action='store_true',
                        help='Use transfer learning with MobileNetV2')
    args = parser.parse_args()

    train(args.data_dir, args.epochs, args.batch_size, args.transfer)


if __name__ == '__main__':
    main()
