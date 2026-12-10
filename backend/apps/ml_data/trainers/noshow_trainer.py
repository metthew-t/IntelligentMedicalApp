"""
No-Show Prediction Model Trainer.

Trains machine learning models to predict appointment no-shows.
Uses multiple algorithms and selects the best performer.
"""
import os
import json
import pickle
from datetime import datetime
from pathlib import Path

import pandas as pd
import numpy as np

# Note: These imports will work once ML dependencies are installed
# For now, they're here as placeholders showing the architecture
try:
    from sklearn.model_selection import train_test_split, cross_val_score
    from sklearn.preprocessing import StandardScaler
    from sklearn.linear_model import LogisticRegression
    from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
    from sklearn.metrics import (
        accuracy_score, precision_score, recall_score, f1_score,
        roc_auc_score, classification_report, confusion_matrix
    )
    import joblib
    SKLEARN_AVAILABLE = True
except ImportError:
    SKLEARN_AVAILABLE = False
    print("Warning: scikit-learn not installed. ML training will use mock mode.")


class NoShowPredictor:
    """
    No-Show Prediction Model with multiple algorithm support.
    """
    
    def __init__(self, model_dir='ml_models/noshow'):
        """
        Initialize predictor.
        
        Args:
            model_dir: Directory to save/load models
        """
        self.model_dir = Path(model_dir)
        self.model_dir.mkdir(parents=True, exist_ok=True)
        
        self.model = None
        self.scaler = None
        self.feature_columns = None
        self.metrics = {}
        self.feature_importances = {}
    
    def prepare_features(self, df):
        """
        Prepare features for training/prediction.
        
        Args:
            df: DataFrame with appointment data
        
        Returns:
            X (features), y (target)
        """
        # Select feature columns
        feature_cols = [
            # Time features
            'day_of_week', 'day_of_month', 'month', 'is_weekend',
            'hour_of_day', 'is_morning', 'is_afternoon', 'is_evening',
            'lead_time_days',
            
            # Appointment features
            'appointment_duration_minutes', 'appointment_priority_score',
            'requires_preparation',
            
            # Patient features
            'patient_age', 'patient_gender',
            
            # History features
            'total_past_appointments', 'past_completed', 'past_no_shows',
            'past_cancellations', 'past_no_show_rate', 'past_cancellation_rate',
            'days_since_last_appointment', 'is_new_patient',
            
            # Provider features
            'provider_avg_running_late',
            
            # Communication features
            'reminder_sent', 'confirmation_requested', 'confirmed',
            'days_between_reminder_and_appointment',
        ]
        
        # Handle missing values
        df = df.copy()
        for col in feature_cols:
            if col in df.columns:
                if df[col].dtype in ['float64', 'int64']:
                    df[col] = df[col].fillna(df[col].median())
                else:
                    df[col] = df[col].fillna(0)
        
        # Extract features and target
        X = df[feature_cols].copy()
        y = df['no_show'].copy()
        
        self.feature_columns = feature_cols
        
        return X, y
    
    def train(self, df, test_size=0.2, random_state=42):
        """
        Train no-show prediction model.
        
        Args:
            df: DataFrame with training data
            test_size: Proportion of data for testing
            random_state: Random seed for reproducibility
        
        Returns:
            Dict with training results
        """
        if not SKLEARN_AVAILABLE:
            return self._mock_train(df)
        
        print(f"Training no-show prediction model on {len(df)} records...")
        
        # Prepare features
        X, y = self.prepare_features(df)
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=test_size, random_state=random_state, stratify=y
        )
        
        print(f"Training set: {len(X_train)} records")
        print(f"Test set: {len(X_test)} records")
        print(f"No-show rate in training: {y_train.mean():.2%}")
        print(f"No-show rate in test: {y_test.mean():.2%}")
        
        # Scale features
        self.scaler = StandardScaler()
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train multiple models
        models = {
            'Logistic Regression': LogisticRegression(
                max_iter=1000,
                random_state=random_state,
                class_weight='balanced'
            ),
            'Random Forest': RandomForestClassifier(
                n_estimators=100,
                max_depth=10,
                random_state=random_state,
                class_weight='balanced'
            ),
            'Gradient Boosting': GradientBoostingClassifier(
                n_estimators=100,
                max_depth=5,
                random_state=random_state
            ),
        }
        
        results = {}
        
        for name, model in models.items():
            print(f"\nTraining {name}...")
            
            # Train model
            model.fit(X_train_scaled, y_train)
            
            # Predictions
            y_pred = model.predict(X_test_scaled)
            y_pred_proba = model.predict_proba(X_test_scaled)[:, 1]
            
            # Calculate metrics
            metrics = {
                'accuracy': accuracy_score(y_test, y_pred),
                'precision': precision_score(y_test, y_pred, zero_division=0),
                'recall': recall_score(y_test, y_pred, zero_division=0),
                'f1_score': f1_score(y_test, y_pred, zero_division=0),
                'auc_roc': roc_auc_score(y_test, y_pred_proba),
            }
            
            results[name] = {
                'model': model,
                'metrics': metrics,
            }
            
            print(f"  Accuracy:  {metrics['accuracy']:.4f}")
            print(f"  Precision: {metrics['precision']:.4f}")
            print(f"  Recall:    {metrics['recall']:.4f}")
            print(f"  F1 Score:  {metrics['f1_score']:.4f}")
            print(f"  AUC-ROC:   {metrics['auc_roc']:.4f}")
        
        # Select best model (based on F1 score)
        best_model_name = max(results.keys(), key=lambda k: results[k]['metrics']['f1_score'])
        best_model = results[best_model_name]['model']
        best_metrics = results[best_model_name]['metrics']
        
        print(f"\nBest model: {best_model_name}")
        print(f"F1 Score: {best_metrics['f1_score']:.4f}")
        
        # Store best model
        self.model = best_model
        self.metrics = best_metrics
        
        # Feature importance (if available)
        if hasattr(best_model, 'feature_importances_'):
            importances = best_model.feature_importances_
            self.feature_importances = dict(zip(self.feature_columns, importances))
            
            # Sort and display top 10
            sorted_features = sorted(
                self.feature_importances.items(),
                key=lambda x: x[1],
                reverse=True
            )
            
            print("\nTop 10 Most Important Features:")
            for i, (feature, importance) in enumerate(sorted_features[:10], 1):
                print(f"  {i}. {feature}: {importance:.4f}")
        
        # Save model
        self.save_model(f"noshow_model_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pkl")
        
        return {
            'best_model': best_model_name,
            'metrics': best_metrics,
            'feature_importances': self.feature_importances,
            'training_records': len(X_train),
            'test_records': len(X_test),
        }
    
    def predict(self, X):
        """
        Predict no-show probability.
        
        Args:
            X: DataFrame or array with features
        
        Returns:
            Array of probabilities
        """
        if not SKLEARN_AVAILABLE or self.model is None:
            # Return mock predictions if sklearn not available
            if isinstance(X, pd.DataFrame):
                return np.random.uniform(0.1, 0.5, len(X))
            else:
                return np.random.uniform(0.1, 0.5, 1)[0]
        
        # Ensure X has correct columns
        if isinstance(X, pd.DataFrame):
            X = X[self.feature_columns]
        
        # Scale features
        X_scaled = self.scaler.transform(X)
        
        # Predict probability of no-show (class 1)
        probabilities = self.model.predict_proba(X_scaled)[:, 1]
        
        return probabilities
    
    def predict_single(self, features_dict):
        """
        Predict no-show probability for a single appointment.
        
        Args:
            features_dict: Dict with feature values
        
        Returns:
            Probability of no-show (0-1)
        """
        # Convert to DataFrame
        df = pd.DataFrame([features_dict])
        
        # Predict
        probability = self.predict(df)[0]
        
        return float(probability)
    
    def save_model(self, filename):
        """
        Save trained model to disk.
        
        Args:
            filename: Name of file to save
        """
        if not SKLEARN_AVAILABLE:
            print("Skipping model save (scikit-learn not available)")
            return
        
        filepath = self.model_dir / filename
        
        model_data = {
            'model': self.model,
            'scaler': self.scaler,
            'feature_columns': self.feature_columns,
            'metrics': self.metrics,
            'feature_importances': self.feature_importances,
            'trained_at': datetime.now().isoformat(),
        }
        
        with open(filepath, 'wb') as f:
            pickle.dump(model_data, f)
        
        print(f"Model saved to: {filepath}")
        
        # Also save metrics as JSON
        metrics_file = self.model_dir / filename.replace('.pkl', '_metrics.json')
        with open(metrics_file, 'w') as f:
            json.dump({
                'metrics': self.metrics,
                'feature_importances': self.feature_importances,
                'trained_at': datetime.now().isoformat(),
            }, f, indent=2)
        
        print(f"Metrics saved to: {metrics_file}")
    
    def load_model(self, filename):
        """
        Load trained model from disk.
        
        Args:
            filename: Name of file to load
        """
        if not SKLEARN_AVAILABLE:
            print("Cannot load model (scikit-learn not available)")
            return
        
        filepath = self.model_dir / filename
        
        with open(filepath, 'rb') as f:
            model_data = pickle.load(f)
        
        self.model = model_data['model']
        self.scaler = model_data['scaler']
        self.feature_columns = model_data['feature_columns']
        self.metrics = model_data['metrics']
        self.feature_importances = model_data.get('feature_importances', {})
        
        print(f"Model loaded from: {filepath}")
        print(f"Model trained at: {model_data.get('trained_at', 'unknown')}")
        print(f"Model metrics: {self.metrics}")
    
    def _mock_train(self, df):
        """Mock training when sklearn is not available."""
        print("\n=== MOCK TRAINING MODE ===")
        print("scikit-learn not installed. Simulating training...")
        print(f"Would train on {len(df)} records")
        
        # Mock metrics
        self.metrics = {
            'accuracy': 0.85,
            'precision': 0.75,
            'recall': 0.68,
            'f1_score': 0.71,
            'auc_roc': 0.82,
        }
        
        # Mock feature importances
        self.feature_importances = {
            'past_no_show_rate': 0.25,
            'lead_time_days': 0.18,
            'is_new_patient': 0.12,
            'confirmed': 0.10,
            'days_since_last_appointment': 0.08,
        }
        
        print("\nMock Training Results:")
        print(f"  Accuracy:  {self.metrics['accuracy']:.4f}")
        print(f"  Precision: {self.metrics['precision']:.4f}")
        print(f"  Recall:    {self.metrics['recall']:.4f}")
        print(f"  F1 Score:  {self.metrics['f1_score']:.4f}")
        print(f"  AUC-ROC:   {self.metrics['auc_roc']:.4f}")
        
        print("\nTop Features (mock):")
        for feature, importance in list(self.feature_importances.items())[:5]:
            print(f"  {feature}: {importance:.4f}")
        
        return {
            'best_model': 'Mock Model',
            'metrics': self.metrics,
            'feature_importances': self.feature_importances,
            'training_records': int(len(df) * 0.8),
            'test_records': int(len(df) * 0.2),
        }
