"""
Model Registry - Layer 1
Manages trained models with versioning, metadata, and governance
"""

import json
import pickle
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import hashlib
import shutil
import pandas as pd


class ModelRegistry:
    """
    Registry for managing trained models with versioning and metadata
    Integrates with Watsonx.governance for audit trail
    """
    
    def __init__(self, registry_dir: str = "models", logger=None):
        """
        Initialize Model Registry
        
        Args:
            registry_dir: Directory to store models and metadata
            logger: Logger instance for audit trail
        """
        self.registry_dir = Path(registry_dir)
        self.logger = logger
        self.models = {}
        
        # Create directory structure
        self.registry_dir.mkdir(parents=True, exist_ok=True)
        (self.registry_dir / "active").mkdir(exist_ok=True)
        (self.registry_dir / "archive").mkdir(exist_ok=True)
        (self.registry_dir / "metadata").mkdir(exist_ok=True)
        
        # Load existing registry
        self._load_registry()
        
        if self.logger:
            self.logger.log_event("model_registry_initialized", {"registry_dir": str(self.registry_dir)})
    
    def register_model(self,
                      model: Any,
                      model_name: str,
                      model_type: str,
                      metrics: Dict,
                      hyperparameters: Dict,
                      feature_names: List[str],
                      version: Optional[str] = None,
                      description: Optional[str] = None,
                      tags: Optional[List[str]] = None) -> Dict:
        """
        Register a trained model with metadata
        
        Args:
            model: Trained model object
            model_name: Name of the model
            model_type: Type of model (lightgbm, xgboost, etc.)
            metrics: Training/validation metrics
            hyperparameters: Model hyperparameters
            feature_names: List of feature names
            version: Version identifier (auto-generated if None)
            description: Model description
            tags: List of tags for categorization
            
        Returns:
            Model metadata dictionary
        """
        # Generate version if not provided
        if version is None:
            version = self._generate_version()
        
        # Create model ID
        model_id = f"{model_name}_{version}"
        
        # Save model file
        model_path = self.registry_dir / "active" / f"{model_id}.pkl"
        with open(model_path, 'wb') as f:
            pickle.dump(model, f)
        
        # Calculate model hash
        model_hash = self._calculate_file_hash(model_path)
        
        # Create metadata
        metadata = {
            "model_id": model_id,
            "model_name": model_name,
            "version": version,
            "model_type": model_type,
            "description": description or f"{model_type} model for audio forensics",
            "tags": tags or [],
            "created_at": datetime.now().isoformat(),
            "model_path": str(model_path),
            "model_hash": model_hash,
            "metrics": metrics,
            "hyperparameters": hyperparameters,
            "feature_names": feature_names,
            "feature_count": len(feature_names),
            "status": "active"
        }
        
        # Save metadata
        metadata_path = self.registry_dir / "metadata" / f"{model_id}_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        # Update registry
        self.models[model_id] = metadata
        self._save_registry()
        
        if self.logger:
            self.logger.log_event("model_registered", {
                "model_id": model_id,
                "model_type": model_type,
                "version": version
            })
        
        return metadata
    
    def get_model(self, model_id: str) -> Any:
        """
        Load a model by ID
        
        Args:
            model_id: Model identifier
            
        Returns:
            Loaded model object
        """
        if model_id not in self.models:
            raise ValueError(f"Model not found: {model_id}")
        
        metadata = self.models[model_id]
        model_path = Path(metadata["model_path"])
        
        if not model_path.exists():
            raise FileNotFoundError(f"Model file not found: {model_path}")
        
        with open(model_path, 'rb') as f:
            model = pickle.load(f)
        
        if self.logger:
            self.logger.log_event("model_loaded", {"model_id": model_id})
        
        return model
    
    def get_latest_model(self, model_name: str) -> Tuple[Any, Dict]:
        """
        Get the latest version of a model by name
        
        Args:
            model_name: Name of the model
            
        Returns:
            Tuple of (model, metadata)
        """
        # Find all versions of this model
        model_versions = [
            (model_id, metadata) 
            for model_id, metadata in self.models.items() 
            if metadata["model_name"] == model_name and metadata["status"] == "active"
        ]
        
        if not model_versions:
            raise ValueError(f"No active models found with name: {model_name}")
        
        # Sort by creation date (most recent first)
        model_versions.sort(key=lambda x: x[1]["created_at"], reverse=True)
        
        latest_id, latest_metadata = model_versions[0]
        model = self.get_model(latest_id)
        
        return model, latest_metadata
    
    def get_best_model(self, model_name: str, metric: str = "val_f1") -> Tuple[Any, Dict]:
        """
        Get the best performing model by name based on a metric
        
        Args:
            model_name: Name of the model
            metric: Metric to use for comparison (e.g., 'val_f1', 'val_accuracy')
            
        Returns:
            Tuple of (model, metadata)
        """
        # Find all versions of this model
        model_versions = [
            (model_id, metadata) 
            for model_id, metadata in self.models.items() 
            if metadata["model_name"] == model_name and metadata["status"] == "active"
        ]
        
        if not model_versions:
            raise ValueError(f"No active models found with name: {model_name}")
        
        # Filter models that have the specified metric
        model_versions = [
            (model_id, metadata)
            for model_id, metadata in model_versions
            if metric in metadata.get("metrics", {})
        ]
        
        if not model_versions:
            raise ValueError(f"No models found with metric: {metric}")
        
        # Sort by metric (highest first)
        model_versions.sort(key=lambda x: x[1]["metrics"][metric], reverse=True)
        
        best_id, best_metadata = model_versions[0]
        model = self.get_model(best_id)
        
        return model, best_metadata
    
    def list_models(self, 
                   model_name: Optional[str] = None,
                   status: Optional[str] = None,
                   tags: Optional[List[str]] = None) -> List[Dict]:
        """
        List models with optional filtering
        
        Args:
            model_name: Filter by model name
            status: Filter by status ('active', 'archived')
            tags: Filter by tags
            
        Returns:
            List of model metadata dictionaries
        """
        models = list(self.models.values())
        
        # Apply filters
        if model_name:
            models = [m for m in models if m["model_name"] == model_name]
        
        if status:
            models = [m for m in models if m["status"] == status]
        
        if tags:
            models = [m for m in models if any(tag in m.get("tags", []) for tag in tags)]
        
        # Sort by creation date (most recent first)
        models.sort(key=lambda x: x["created_at"], reverse=True)
        
        return models
    
    def get_model_metadata(self, model_id: str) -> Dict:
        """Get metadata for a specific model"""
        if model_id not in self.models:
            raise ValueError(f"Model not found: {model_id}")
        return self.models[model_id]
    
    def archive_model(self, model_id: str):
        """
        Archive a model (move to archive, mark as inactive)
        
        Args:
            model_id: Model identifier
        """
        if model_id not in self.models:
            raise ValueError(f"Model not found: {model_id}")
        
        metadata = self.models[model_id]
        model_path = Path(metadata["model_path"])
        
        # Move model file to archive
        archive_path = self.registry_dir / "archive" / model_path.name
        if model_path.exists():
            shutil.move(str(model_path), str(archive_path))
        
        # Update metadata
        metadata["status"] = "archived"
        metadata["archived_at"] = datetime.now().isoformat()
        metadata["model_path"] = str(archive_path)
        
        # Save updated metadata
        metadata_path = self.registry_dir / "metadata" / f"{model_id}_metadata.json"
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2)
        
        self._save_registry()
        
        if self.logger:
            self.logger.log_event("model_archived", {"model_id": model_id})
    
    def delete_model(self, model_id: str):
        """
        Permanently delete a model
        
        Args:
            model_id: Model identifier
        """
        if model_id not in self.models:
            raise ValueError(f"Model not found: {model_id}")
        
        metadata = self.models[model_id]
        model_path = Path(metadata["model_path"])
        
        # Delete model file
        if model_path.exists():
            model_path.unlink()
        
        # Delete metadata file
        metadata_path = self.registry_dir / "metadata" / f"{model_id}_metadata.json"
        if metadata_path.exists():
            metadata_path.unlink()
        
        # Remove from registry
        del self.models[model_id]
        self._save_registry()
        
        if self.logger:
            self.logger.log_event("model_deleted", {"model_id": model_id})
    
    def compare_models(self, model_ids: List[str], metrics: Optional[List[str]] = None) -> pd.DataFrame:
        """
        Compare multiple models
        
        Args:
            model_ids: List of model IDs to compare
            metrics: List of metrics to compare (None for all)
            
        Returns:
            DataFrame with comparison
        """
        import pandas as pd
        
        comparison_data = []
        
        for model_id in model_ids:
            if model_id not in self.models:
                continue
            
            metadata = self.models[model_id]
            row = {
                "model_id": model_id,
                "model_name": metadata["model_name"],
                "version": metadata["version"],
                "model_type": metadata["model_type"],
                "created_at": metadata["created_at"],
                "status": metadata["status"]
            }
            
            # Add metrics
            model_metrics = metadata.get("metrics", {})
            if metrics:
                for metric in metrics:
                    row[metric] = model_metrics.get(metric)
            else:
                row.update(model_metrics)
            
            comparison_data.append(row)
        
        return pd.DataFrame(comparison_data)
    
    def _generate_version(self) -> str:
        """Generate version identifier"""
        return datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def _calculate_file_hash(self, filepath: Path) -> str:
        """Calculate SHA256 hash of file"""
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def _load_registry(self):
        """Load registry from disk"""
        registry_file = self.registry_dir / "registry.json"
        if registry_file.exists():
            with open(registry_file, 'r') as f:
                self.models = json.load(f)
    
    def _save_registry(self):
        """Save registry to disk"""
        registry_file = self.registry_dir / "registry.json"
        with open(registry_file, 'w') as f:
            json.dump(self.models, f, indent=2)
    
    def export_model_card(self, model_id: str, output_path: str):
        """
        Export model card (comprehensive documentation)
        
        Args:
            model_id: Model identifier
            output_path: Path to save model card
        """
        if model_id not in self.models:
            raise ValueError(f"Model not found: {model_id}")
        
        metadata = self.models[model_id]
        
        model_card = {
            "model_information": {
                "model_id": metadata["model_id"],
                "model_name": metadata["model_name"],
                "version": metadata["version"],
                "model_type": metadata["model_type"],
                "description": metadata["description"]
            },
            "intended_use": {
                "primary_use": "Audio forensics - deepfake and tampering detection",
                "out_of_scope": "Real-time streaming, non-forensic applications"
            },
            "performance": metadata.get("metrics", {}),
            "model_details": {
                "hyperparameters": metadata.get("hyperparameters", {}),
                "feature_count": metadata.get("feature_count", 0),
                "feature_names": metadata.get("feature_names", [])
            },
            "governance": {
                "created_at": metadata["created_at"],
                "status": metadata["status"],
                "model_hash": metadata["model_hash"]
            }
        }
        
        output_path = Path(output_path)
        with open(output_path, 'w') as f:
            json.dump(model_card, f, indent=2)
        
        if self.logger:
            self.logger.log_event("model_card_exported", {
                "model_id": model_id,
                "output_path": str(output_path)
            })
        
        return output_path

