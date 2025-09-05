import os
import argparse
import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import Input, Conv2D, MaxPooling2D, UpSampling2D, concatenate
from tensorflow.keras.optimizers import Adam
from tensorflow.keras.callbacks import ModelCheckpoint, EarlyStopping, ReduceLROnPlateau
import xgboost as xgb
from lightgbm import LGBMClassifier
from sklearn.ensemble import RandomForestClassifier
from imblearn.over_sampling import SMOTE

from utils import set_seed, save_model
from preprocess import ImagePreprocessor, TabularDataPreprocessor

def create_unet_model(input_size=(256, 256, 3), num_classes=5):
    """Create U-Net model for image segmentation"""
    inputs = Input(input_size)
    
    # Downsample path
    c1 = Conv2D(64, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(inputs)
    c1 = Conv2D(64, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(c1)
    p1 = MaxPooling2D((2, 2))(c1)
    
    c2 = Conv2D(128, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(p1)
    c2 = Conv2D(128, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(c2)
    p2 = MaxPooling2D((2, 2))(c2)
    
    c3 = Conv2D(256, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(p2)
    c3 = Conv2D(256, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(c3)
    p3 = MaxPooling2D((2, 2))(c3)
    
    c4 = Conv2D(512, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(p3)
    c4 = Conv2D(512, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(c4)
    p4 = MaxPooling2D((2, 2))(c4)
    
    # Bottleneck
    c5 = Conv2D(1024, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(p4)
    c5 = Conv2D(1024, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(c5)
    
    # Upsample path
    u6 = UpSampling2D((2, 2))(c5)
    u6 = concatenate([u6, c4])
    c6 = Conv2D(512, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(u6)
    c6 = Conv2D(512, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(c6)
    
    u7 = UpSampling2D((2, 2))(c6)
    u7 = concatenate([u7, c3])
    c7 = Conv2D(256, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(u7)
    c7 = Conv2D(256, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(c7)
    
    u8 = UpSampling2D((2, 2))(c7)
    u8 = concatenate([u8, c2])
    c8 = Conv2D(128, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(u8)
    c8 = Conv2D(128, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(c8)
    
    u9 = UpSampling2D((2, 2))(c8)
    u9 = concatenate([u9, c1])
    c9 = Conv2D(64, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(u9)
    c9 = Conv2D(64, (3, 3), activation='relu', kernel_initializer='he_normal', padding='same')(c9)
    
    # Output layer
    outputs = Conv2D(num_classes, (1, 1), activation='softmax')(c9)
    
    model = Model(inputs=[inputs], outputs=[outputs])
    model.compile(optimizer=Adam(learning_rate=1e-4),
                  loss='categorical_crossentropy',
                  metrics=['accuracy'])
    
    return model

def train_image_segmentation_model(data_dir, model_save_path, epochs=50, batch_size=16):
    """Train image segmentation model"""
    # Preprocess images
    preprocessor = ImagePreprocessor()
    
    # Load images and masks
    image_dir = os.path.join(data_dir, 'images')
    mask_dir = os.path.join(data_dir, 'masks')
    
    X, y = preprocessor.load_images(image_dir, mask_dir)
    
    # Split data
    X_train, X_val, y_train, y_val = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # Create model
    model = create_unet_model(input_size=X.shape[1:], num_classes=y.shape[-1])
    
    # Define callbacks
    callbacks = [
        ModelCheckpoint(model_save_path, save_best_only=True, monitor='val_loss', mode='min'),
        EarlyStopping(patience=10, monitor='val_loss', mode='min'),
        ReduceLROnPlateau(monitor='val_loss', factor=0.2, patience=5, min_lr=1e-7)
    ]
    
    # Train model
    history = model.fit(
        X_train, y_train,
        batch_size=batch_size,
        epochs=epochs,
        validation_data=(X_val, y_val),
        callbacks=callbacks
    )
    
    return model, history

def train_scheme_recommendation_model(data_path, model_save_path, model_type='xgboost'):
    """Train scheme recommendation model"""
    # Preprocess data
    preprocessor = TabularDataPreprocessor()
    X, y = preprocessor.load_and_preprocess_data(data_path)
    
    # Handle class imbalance
    smote = SMOTE(random_state=42)
    X_resampled, y_resampled = smote.fit_resample(X, y)
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X_resampled, y_resampled, test_size=0.2, random_state=42
    )
    
    # Train model based on selected type
    if model_type == 'xgboost':
        model = xgb.XGBClassifier(
            n_estimators=1000,
            learning_rate=0.05,
            max_depth=6,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42,
            eval_metric='mlogloss'
        )
    elif model_type == 'lightgbm':
        model = LGBMClassifier(
            n_estimators=1000,
            learning_rate=0.05,
            max_depth=6,
            subsample=0.8,
            colsample_bytree=0.8,
            random_state=42
        )
    elif model_type == 'randomforest':
        model = RandomForestClassifier(
            n_estimators=500,
            max_depth=10,
            random_state=42
        )
    else:
        raise ValueError(f"Unknown model type: {model_type}")
    
    # Train model
    model.fit(X_train, y_train)
    
    # Evaluate model
    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    f1 = f1_score(y_test, y_pred, average='weighted')
    
    print(f"Model: {model_type}")
    print(f"Accuracy: {accuracy:.4f}")
    print(f"F1 Score: {f1:.4f}")
    
    # Save model and preprocessing artifacts
    save_model(model, model_save_path)
    preprocessor.save_preprocessing_artifacts(
        os.path.join(os.path.dirname(model_save_path), 'preprocessing_artifacts.pkl')
    )
    
    return model, (accuracy, f1)

def main():
    """Main function to train models based on command line arguments"""
    parser = argparse.ArgumentParser(description='Train ML models for FRA Atlas')
    parser.add_argument('--model_type', type=str, required=True, 
                       choices=['segmentation', 'recommendation'],
                       help='Type of model to train')
    parser.add_argument('--data_path', type=str, required=True,
                       help='Path to training data')
    parser.add_argument('--model_save_path', type=str, required=True,
                       help='Path to save trained model')
    parser.add_argument('--epochs', type=int, default=50,
                       help='Number of training epochs (for segmentation)')
    parser.add_argument('--batch_size', type=int, default=16,
                       help='Batch size (for segmentation)')
    parser.add_argument('--recommendation_model', type=str, default='xgboost',
                       choices=['xgboost', 'lightgbm', 'randomforest'],
                       help='Type of recommendation model to train')
    
    args = parser.parse_args()
    
    # Set seed for reproducibility
    set_seed()
    
    if args.model_type == 'segmentation':
        print("Training image segmentation model...")
        model, history = train_image_segmentation_model(
            args.data_path, 
            args.model_save_path,
            epochs=args.epochs,
            batch_size=args.batch_size
        )
        print(f"Segmentation model trained and saved to {args.model_save_path}")
        
    elif args.model_type == 'recommendation':
        print("Training scheme recommendation model...")
        model, metrics = train_scheme_recommendation_model(
            args.data_path,
            args.model_save_path,
            model_type=args.recommendation_model
        )
        print(f"Recommendation model trained and saved to {args.model_save_path}")
        print(f"Accuracy: {metrics[0]:.4f}, F1 Score: {metrics[1]:.4f}")

if __name__ == "__main__":
    main()