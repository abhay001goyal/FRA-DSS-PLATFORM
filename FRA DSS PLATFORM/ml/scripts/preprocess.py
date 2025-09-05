import os
import numpy as np
import pandas as pd
import cv2
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.utils import class_weight
import tensorflow as tf
from tensorflow.keras.utils import to_categorical
import joblib

class ImagePreprocessor:
    """Preprocess satellite images for segmentation"""
    
    def __init__(self, img_size=(256, 256)):
        self.img_size = img_size
        
    def load_images(self, image_dir, mask_dir=None):
        """Load and preprocess images and masks"""
        images = []
        masks = []
        
        image_files = sorted([f for f in os.listdir(image_dir) if f.endswith(('.tif', '.tiff', '.jpg', '.png'))])
        
        for img_file in image_files:
            # Load image
            img_path = os.path.join(image_dir, img_file)
            image = cv2.imread(img_path)
            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            image = cv2.resize(image, self.img_size)
            images.append(image)
            
            # Load corresponding mask if available
            if mask_dir:
                mask_path = os.path.join(mask_dir, img_file)
                if os.path.exists(mask_path):
                    mask = cv2.imread(mask_path, cv2.IMREAD_GRAYSCALE)
                    mask = cv2.resize(mask, self.img_size, interpolation=cv2.INTER_NEAREST)
                    masks.append(mask)
        
        images = np.array(images, dtype=np.float32) / 255.0
        
        if masks:
            masks = np.array(masks, dtype=np.float32)
            # Convert masks to categorical if needed
            if len(np.unique(masks)) > 2:
                masks = to_categorical(masks, num_classes=len(np.unique(masks)))
            return images, masks
        
        return images
    
    def augment_images(self, images, masks=None, augmentation_factor=2):
        """Apply data augmentation to images and masks"""
        from albumentations import (
            HorizontalFlip, VerticalFlip, Rotate, RandomBrightnessContrast,
            GaussianBlur, ElasticTransform, Compose
        )
        
        augmented_images = []
        augmented_masks = [] if masks is not None else None
        
        # Define augmentation pipeline
        augmentation = Compose([
            HorizontalFlip(p=0.5),
            VerticalFlip(p=0.5),
            Rotate(limit=30, p=0.5),
            RandomBrightnessContrast(p=0.3),
            GaussianBlur(blur_limit=3, p=0.2),
            ElasticTransform(alpha=1, sigma=50, alpha_affine=50, p=0.2)
        ])
        
        for _ in range(augmentation_factor):
            for i in range(len(images)):
                if masks is not None:
                    augmented = augmentation(image=images[i], mask=masks[i])
                    augmented_images.append(augmented['image'])
                    augmented_masks.append(augmented['mask'])
                else:
                    augmented = augmentation(image=images[i])
                    augmented_images.append(augmented['image'])
        
        if masks is not None:
            return np.array(augmented_images), np.array(augmented_masks)
        return np.array(augmented_images)

class TabularDataPreprocessor:
    """Preprocess tabular data for scheme recommendation"""
    
    def __init__(self):
        self.label_encoders = {}
        self.scaler = StandardScaler()
        
    def load_and_preprocess_data(self, data_path):
        """Load and preprocess tabular data"""
        df = pd.read_csv(data_path)
        
        # Handle missing values
        df = self._handle_missing_values(df)
        
        # Encode categorical variables
        df = self._encode_categorical(df)
        
        # Separate features and target
        X = df.drop('scheme_category', axis=1)
        y = df['scheme_category']
        
        # Scale numerical features
        numerical_cols = X.select_dtypes(include=[np.number]).columns
        X[numerical_cols] = self.scaler.fit_transform(X[numerical_cols])
        
        return X, y
    
    def _handle_missing_values(self, df):
        """Handle missing values in the dataset"""
        # Fill numerical missing values with median
        numerical_cols = df.select_dtypes(include=[np.number]).columns
        for col in numerical_cols:
            df[col].fillna(df[col].median(), inplace=True)
        
        # Fill categorical missing values with mode
        categorical_cols = df.select_dtypes(include=['object']).columns
        for col in categorical_cols:
            df[col].fillna(df[col].mode()[0], inplace=True)
        
        return df
    
    def _encode_categorical(self, df):
        """Encode categorical variables"""
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        for col in categorical_cols:
            if col not in self.label_encoders:
                self.label_encoders[col] = LabelEncoder()
                df[col] = self.label_encoders[col].fit_transform(df[col])
            else:
                df[col] = self.label_encoders[col].transform(df[col])
        
        return df
    
    def save_preprocessing_artifacts(self, save_path):
        """Save preprocessing artifacts for future use"""
        joblib.dump({
            'label_encoders': self.label_encoders,
            'scaler': self.scaler
        }, save_path)
    
    def load_preprocessing_artifacts(self, load_path):
        """Load preprocessing artifacts"""
        artifacts = joblib.load(load_path)
        self.label_encoders = artifacts['label_encoders']
        self.scaler = artifacts['scaler']
        