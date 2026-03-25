"""
Machine Learning Models for Stress Classification
Options: Random Forest, XGBoost, Neural Network
"""

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report, confusion_matrix, accuracy_score
import xgboost as xgb
import pickle
import os
from config import RANDOM_FOREST_PARAMS, XGBOOST_PARAMS, RESULTS_DIR, CLASS_LABELS

class StressClassifier:
    def __init__(self, model_type='random_forest'):
        """
        Initialize classifier
        model_type: 'random_forest', 'xgboost'
        """
        self.model_type = model_type
        self.model = None
        self.scaler = StandardScaler()
        self.feature_names = []
        self.is_trained = False
    
    def _initialize_model(self):
        """Create model instance"""
        if self.model_type == 'random_forest':
            self.model = RandomForestClassifier(**RANDOM_FOREST_PARAMS)
        elif self.model_type == 'xgboost':
            self.model = xgb.XGBClassifier(**XGBOOST_PARAMS)
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def prepare_training_data(self, et, rainfall, ndvi, infiltration, slope, target):
        """
        Prepare features and target for training
        Features: ET, Rainfall, NDVI, Infiltration, Slope
        Target: Stress class (0, 1, 2, 3)
        """
        # Stack features
        features = np.stack([et.flatten(), rainfall.flatten(), 
                            ndvi.flatten(), infiltration.flatten(), 
                            slope.flatten()], axis=1)
        
        # Remove NaN rows
        valid_mask = ~np.isnan(features).any(axis=1) & ~np.isnan(target.flatten())
        X = features[valid_mask]
        y = target.flatten()[valid_mask]
        
        self.feature_names = ['ET', 'Rainfall', 'NDVI', 'Infiltration', 'Slope']
        
        print(f"[OK] Prepared training data: {X.shape[0]} samples, {X.shape[1]} features")
        print(f"  Features: {self.feature_names}")
        print(f"  Class distribution: {np.unique(y, return_counts=True)}")
        
        return X, y
    
    def train(self, X, y, test_size=0.2):
        """Train the model"""
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=42, stratify=y
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Initialize and train
        self._initialize_model()
        self.model.fit(X_train_scaled, y_train)
        self.is_trained = True
        
        # Evaluate
        y_pred = self.model.predict(X_test_scaled)
        accuracy = accuracy_score(y_test, y_pred)
        
        print(f"\n{'='*50}")
        print(f"MODEL TRAINING - {self.model_type.upper()}")
        print(f"{'='*50}")
        print(f"Train size: {X_train.shape[0]}")
        print(f"Test size:  {X_test.shape[0]}")
        print(f"Accuracy:   {accuracy:.4f}")
        print(f"\nClassification Report:")
        # Get unique labels that exist in predictions
        unique_labels = sorted(np.unique(np.concatenate([y_test, y_pred])))
        target_names = [CLASS_LABELS[int(i)] for i in unique_labels]
        print(classification_report(y_test, y_pred, 
                                   labels=unique_labels,
                                   target_names=target_names))
        print(f"{'='*50}\n")
        
        # Feature importance
        if hasattr(self.model, 'feature_importances_'):
            print(f"Feature Importance:")
            for name, importance in zip(self.feature_names, self.model.feature_importances_):
                print(f"  {name:15s}: {importance:6.4f}")
            print()
        
        return accuracy
    
    def predict_map(self, et, rainfall, ndvi, infiltration, slope):
        """
        Predict stress classification for entire rasters
        """
        if not self.is_trained:
            raise RuntimeError("Model not trained yet!")
        
        # Prepare data
        h, w = et.shape
        features = np.stack([et.flatten(), rainfall.flatten(), 
                            ndvi.flatten(), infiltration.flatten(), 
                            slope.flatten()], axis=1)
        
        # Scale
        features_scaled = self.scaler.transform(features)
        
        # Predict
        predictions = self.model.predict(features_scaled)
        
        # Reshape to original size
        predictions_map = predictions.reshape((h, w))
        
        print(f"[OK] Generated prediction map: {predictions_map.shape}")
        
        return predictions_map
    
    def predict_probabilities(self, et, rainfall, ndvi, infiltration, slope):
        """
        Get probability estimates for each class
        """
        if not self.is_trained:
            raise RuntimeError("Model not trained yet!")
        
        h, w = et.shape
        features = np.stack([et.flatten(), rainfall.flatten(), 
                            ndvi.flatten(), infiltration.flatten(), 
                            slope.flatten()], axis=1)
        
        features_scaled = self.scaler.transform(features)
        probs = self.model.predict_proba(features_scaled)
        
        # Reshape (h, w, 4 classes)
        probs_map = probs.reshape((h, w, 4))
        
        print(f"[OK] Generated probability map: {probs_map.shape}")
        
        return probs_map
    
    def save_model(self, filepath):
        """Save trained model"""
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        
        with open(filepath, 'wb') as f:
            pickle.dump({
                'model': self.model,
                'scaler': self.scaler,
                'feature_names': self.feature_names,
                'model_type': self.model_type
            }, f)
        
        print(f"[OK] Saved model to {filepath}")
    
    def load_model(self, filepath):
        """Load previously trained model"""
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
        
        self.model = data['model']
        self.scaler = data['scaler']
        self.feature_names = data['feature_names']
        self.model_type = data['model_type']
        self.is_trained = True
        
        print(f"[OK] Loaded model from {filepath}")
    
    def compare_predictions(self, rule_based_classification, ml_classification):
        """
        Compare rule-based vs ML classifications
        """
        agreement = (rule_based_classification == ml_classification).sum()
        total = rule_based_classification.size
        agreement_pct = (agreement / total) * 100
        
        print(f"\n{'='*50}")
        print(f"COMPARISON: RULE-BASED vs ML")
        print(f"{'='*50}")
        print(f"Total pixels:  {total}")
        print(f"Agreement:     {agreement} ({agreement_pct:.2f}%)")
        print(f"Disagreement:  {total - agreement} ({100 - agreement_pct:.2f}%)")
        
        # Show where they differ
        diff_mask = rule_based_classification != ml_classification
        print(f"\nDisagreement locations:")
        for i in range(4):
            for j in range(4):
                if i != j:
                    count = ((rule_based_classification == i) & 
                            (ml_classification == j)).sum()
                    if count > 0:
                        print(f"  {CLASS_LABELS[i]:20s} -> {CLASS_LABELS[j]:20s}: {count}")
        
        print(f"{'='*50}\n")
        
        return agreement_pct


if __name__ == "__main__":
    print("ML Models - For use in main pipeline")
