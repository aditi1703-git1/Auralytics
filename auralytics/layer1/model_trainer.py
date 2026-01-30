"""
Model Trainer - Layer 1
Trains machine learning models for deepfake and tampering detection
"""

import numpy as np
import pandas as pd
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, Optional, Tuple, Any
import pickle


class ModelTrainer:
    """
    Trains and evaluates ML models for audio forensics
    Supports LightGBM, XGBoost, Random Forest, and other classifiers
    """
    
    def __init__(self, model_type: str = "lightgbm", logger=None):
        """
        Initialize Model Trainer
        
        Args:
            model_type: Type of model ('lightgbm', 'xgboost', 'random_forest', 'logistic')
            logger: Logger instance for audit trail
        """
        self.model_type = model_type
        self.logger = logger
        self.model = None
        self.training_history = {}
        self.feature_importance = {}
        
        if self.logger:
            self.logger.log_event("model_trainer_initialized", {"model_type": model_type})
    
    def train(self, 
             X_train: pd.DataFrame, 
             y_train: pd.Series,
             X_val: Optional[pd.DataFrame] = None,
             y_val: Optional[pd.Series] = None,
             hyperparameters: Optional[Dict] = None) -> Dict:
        """
        Train the model
        
        Args:
            X_train: Training features
            y_train: Training labels
            X_val: Validation features (optional)
            y_val: Validation labels (optional)
            hyperparameters: Model hyperparameters
            
        Returns:
            Training metrics
        """
        if self.logger:
            self.logger.log_event("training_started", {
                "model_type": self.model_type,
                "train_samples": len(X_train),
                "val_samples": len(X_val) if X_val is not None else 0
            })
        
        # Get default hyperparameters if not provided
        if hyperparameters is None:
            hyperparameters = self._get_default_hyperparameters()
        
        # Initialize model
        self.model = self._initialize_model(hyperparameters)
        
        # Train model
        start_time = datetime.now()
        
        if self.model_type == "lightgbm":
            self._train_lightgbm(X_train, y_train, X_val, y_val, hyperparameters)
        elif self.model_type == "xgboost":
            self._train_xgboost(X_train, y_train, X_val, y_val, hyperparameters)
        elif self.model_type == "random_forest":
            self._train_random_forest(X_train, y_train)
        elif self.model_type == "logistic":
            self._train_logistic(X_train, y_train)
        else:
            # Fallback to sklearn-compatible model
            self.model.fit(X_train, y_train)
        
        training_time = (datetime.now() - start_time).total_seconds()
        
        # Calculate metrics
        metrics = self._calculate_metrics(X_train, y_train, X_val, y_val)
        metrics['training_time_seconds'] = training_time
        metrics['hyperparameters'] = hyperparameters
        
        # Extract feature importance
        self.feature_importance = self._extract_feature_importance(X_train.columns)
        metrics['feature_importance'] = self.feature_importance
        
        self.training_history = metrics
        
        if self.logger:
            self.logger.log_event("training_completed", metrics)
        
        return metrics
    
    def _initialize_model(self, hyperparameters: Dict) -> Any:
        """Initialize model based on type"""
        if self.model_type == "lightgbm":
            try:
                import lightgbm as lgb
                return lgb.LGBMClassifier(**hyperparameters)
            except ImportError:
                print("⚠️  LightGBM not installed, falling back to Random Forest")
                from sklearn.ensemble import RandomForestClassifier
                return RandomForestClassifier(**self._get_default_hyperparameters("random_forest"))
        
        elif self.model_type == "xgboost":
            try:
                import xgboost as xgb
                return xgb.XGBClassifier(**hyperparameters)
            except ImportError:
                print("⚠️  XGBoost not installed, falling back to Random Forest")
                from sklearn.ensemble import RandomForestClassifier
                return RandomForestClassifier(**self._get_default_hyperparameters("random_forest"))
        
        elif self.model_type == "random_forest":
            from sklearn.ensemble import RandomForestClassifier
            return RandomForestClassifier(**hyperparameters)
        
        elif self.model_type == "logistic":
            from sklearn.linear_model import LogisticRegression
            return LogisticRegression(**hyperparameters)
        
        else:
            raise ValueError(f"Unknown model type: {self.model_type}")
    
    def _get_default_hyperparameters(self, model_type: Optional[str] = None) -> Dict:
        """Get default hyperparameters for model type"""
        if model_type is None:
            model_type = self.model_type
        
        defaults = {
            "lightgbm": {
                "n_estimators": 100,
                "learning_rate": 0.1,
                "max_depth": 7,
                "num_leaves": 31,
                "random_state": 42,
                "verbose": -1
            },
            "xgboost": {
                "n_estimators": 100,
                "learning_rate": 0.1,
                "max_depth": 7,
                "random_state": 42,
                "verbosity": 0
            },
            "random_forest": {
                "n_estimators": 100,
                "max_depth": 10,
                "random_state": 42,
                "n_jobs": -1
            },
            "logistic": {
                "max_iter": 1000,
                "random_state": 42
            }
        }
        
        return defaults.get(model_type, {})
    
    def _train_lightgbm(self, X_train, y_train, X_val, y_val, hyperparameters):
        """Train LightGBM model"""
        if X_val is not None and y_val is not None:
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                eval_metric='logloss',
                callbacks=[self._get_early_stopping_callback()]
            )
        else:
            self.model.fit(X_train, y_train)
    
    def _train_xgboost(self, X_train, y_train, X_val, y_val, hyperparameters):
        """Train XGBoost model"""
        if X_val is not None and y_val is not None:
            self.model.fit(
                X_train, y_train,
                eval_set=[(X_val, y_val)],
                verbose=False
            )
        else:
            self.model.fit(X_train, y_train)
    
    def _train_random_forest(self, X_train, y_train):
        """Train Random Forest model"""
        self.model.fit(X_train, y_train)
    
    def _train_logistic(self, X_train, y_train):
        """Train Logistic Regression model"""
        self.model.fit(X_train, y_train)
    
    def _get_early_stopping_callback(self):
        """Get early stopping callback for LightGBM"""
        try:
            import lightgbm as lgb
            return lgb.early_stopping(stopping_rounds=10, verbose=False)
        except:
            return None
    
    def _calculate_metrics(self, X_train, y_train, X_val, y_val) -> Dict:
        """Calculate training and validation metrics"""
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
        
        metrics = {}
        
        # Training metrics
        y_train_pred = self.model.predict(X_train)
        y_train_proba = self.model.predict_proba(X_train)[:, 1] if hasattr(self.model, 'predict_proba') else None
        
        metrics['train_accuracy'] = accuracy_score(y_train, y_train_pred)
        metrics['train_precision'] = precision_score(y_train, y_train_pred, average='weighted', zero_division=0)
        metrics['train_recall'] = recall_score(y_train, y_train_pred, average='weighted', zero_division=0)
        metrics['train_f1'] = f1_score(y_train, y_train_pred, average='weighted', zero_division=0)
        
        if y_train_proba is not None:
            try:
                metrics['train_roc_auc'] = roc_auc_score(y_train, y_train_proba)
            except:
                metrics['train_roc_auc'] = None
        
        # Validation metrics
        if X_val is not None and y_val is not None:
            y_val_pred = self.model.predict(X_val)
            y_val_proba = self.model.predict_proba(X_val)[:, 1] if hasattr(self.model, 'predict_proba') else None
            
            metrics['val_accuracy'] = accuracy_score(y_val, y_val_pred)
            metrics['val_precision'] = precision_score(y_val, y_val_pred, average='weighted', zero_division=0)
            metrics['val_recall'] = recall_score(y_val, y_val_pred, average='weighted', zero_division=0)
            metrics['val_f1'] = f1_score(y_val, y_val_pred, average='weighted', zero_division=0)
            
            if y_val_proba is not None:
                try:
                    metrics['val_roc_auc'] = roc_auc_score(y_val, y_val_proba)
                except:
                    metrics['val_roc_auc'] = None
        
        return metrics
    
    def _extract_feature_importance(self, feature_names) -> Dict:
        """Extract feature importance from trained model"""
        importance_dict = {}
        
        if hasattr(self.model, 'feature_importances_'):
            importances = self.model.feature_importances_
            for name, importance in zip(feature_names, importances):
                importance_dict[name] = float(importance)
            
            # Sort by importance
            importance_dict = dict(sorted(importance_dict.items(), key=lambda x: x[1], reverse=True))
        
        return importance_dict
    
    def evaluate(self, X_test: pd.DataFrame, y_test: pd.Series) -> Dict:
        """
        Evaluate model on test set
        
        Args:
            X_test: Test features
            y_test: Test labels
            
        Returns:
            Test metrics
        """
        from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
        
        y_pred = self.model.predict(X_test)
        y_proba = self.model.predict_proba(X_test)[:, 1] if hasattr(self.model, 'predict_proba') else None
        
        metrics = {
            'test_accuracy': accuracy_score(y_test, y_pred),
            'test_precision': precision_score(y_test, y_pred, average='weighted', zero_division=0),
            'test_recall': recall_score(y_test, y_pred, average='weighted', zero_division=0),
            'test_f1': f1_score(y_test, y_pred, average='weighted', zero_division=0),
            'confusion_matrix': confusion_matrix(y_test, y_pred).tolist()
        }
        
        if y_proba is not None:
            try:
                metrics['test_roc_auc'] = roc_auc_score(y_test, y_proba)
            except:
                metrics['test_roc_auc'] = None
        
        if self.logger:
            self.logger.log_event("model_evaluated", metrics)
        
        return metrics
    
    def predict(self, X: pd.DataFrame) -> np.ndarray:
        """Make predictions"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        return self.model.predict(X)
    
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        """Get prediction probabilities"""
        if self.model is None:
            raise ValueError("Model not trained yet")
        if not hasattr(self.model, 'predict_proba'):
            raise ValueError("Model does not support probability predictions")
        return self.model.predict_proba(X)
    
    def save_model(self, filepath: str):
        """Save trained model to file"""
        if self.model is None:
            raise ValueError("No model to save")
        
        filepath = Path(filepath)
        filepath.parent.mkdir(parents=True, exist_ok=True)
        
        with open(filepath, 'wb') as f:
            pickle.dump(self.model, f)
        
        if self.logger:
            self.logger.log_event("model_saved", {"filepath": str(filepath)})
        
        return filepath
    
    def load_model(self, filepath: str):
        """Load trained model from file"""
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Model file not found: {filepath}")
        
        with open(filepath, 'rb') as f:
            self.model = pickle.load(f)
        
        if self.logger:
            self.logger.log_event("model_loaded", {"filepath": str(filepath)})
        
        return self.model
    
    def get_training_history(self) -> Dict:
        """Get training history and metrics"""
        return self.training_history
    
    def get_feature_importance(self, top_n: Optional[int] = None) -> Dict:
        """
        Get feature importance
        
        Args:
            top_n: Return only top N features (None for all)
            
        Returns:
            Dictionary of feature importances
        """
        if top_n is not None:
            return dict(list(self.feature_importance.items())[:top_n])
        return self.feature_importance

