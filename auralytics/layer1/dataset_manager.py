"""
Dataset Manager - Layer 1
Handles dataset loading, preprocessing, validation, and version control
"""

import pandas as pd
import numpy as np
from pathlib import Path
import json
from datetime import datetime
from typing import Dict, Tuple, Optional, List
import hashlib


class DatasetManager:
    """
    Manages forensic audio datasets for model training
    Handles loading, preprocessing, validation, and versioning
    """
    
    def __init__(self, data_dir: str = "data", logger=None):
        """
        Initialize Dataset Manager
        
        Args:
            data_dir: Directory containing datasets
            logger: Logger instance for audit trail
        """
        self.data_dir = Path(data_dir)
        self.logger = logger
        self.dataset = None
        self.metadata = {}
        self.version_history = []
        
        # Create necessary directories
        self.data_dir.mkdir(parents=True, exist_ok=True)
        (self.data_dir / "processed").mkdir(exist_ok=True)
        (self.data_dir / "versions").mkdir(exist_ok=True)
        
        if self.logger:
            self.logger.log_event("dataset_manager_initialized", {"data_dir": str(self.data_dir)})
    
    def load_dataset(self, filepath: str, validate: bool = True) -> pd.DataFrame:
        """
        Load dataset from CSV file
        
        Args:
            filepath: Path to CSV file
            validate: Whether to validate dataset
            
        Returns:
            Loaded DataFrame
        """
        filepath = Path(filepath)
        
        if not filepath.exists():
            raise FileNotFoundError(f"Dataset not found: {filepath}")
        
        if self.logger:
            self.logger.log_event("dataset_loading", {"filepath": str(filepath)})
        
        # Load CSV
        self.dataset = pd.read_csv(filepath)
        
        # Store metadata
        self.metadata = {
            "filepath": str(filepath),
            "loaded_at": datetime.now().isoformat(),
            "rows": len(self.dataset),
            "columns": len(self.dataset.columns),
            "column_names": list(self.dataset.columns),
            "file_hash": self._calculate_file_hash(filepath)
        }
        
        if validate:
            self._validate_dataset()
        
        if self.logger:
            self.logger.log_event("dataset_loaded", self.metadata)
        
        return self.dataset
    
    def _validate_dataset(self):
        """Validate dataset structure and content"""
        if self.dataset is None:
            raise ValueError("No dataset loaded")
        
        validation_results = {
            "missing_values": self.dataset.isnull().sum().to_dict(),
            "duplicate_rows": self.dataset.duplicated().sum(),
            "data_types": self.dataset.dtypes.astype(str).to_dict()
        }
        
        # Check for required columns (common forensic features)
        expected_features = ['label', 'mfcc', 'spectral_centroid', 'spectral_rolloff']
        missing_features = [f for f in expected_features if f not in self.dataset.columns]
        
        if missing_features:
            print(f"⚠️  Warning: Missing expected features: {missing_features}")
        
        self.metadata["validation"] = validation_results
        
        if self.logger:
            self.logger.log_event("dataset_validated", validation_results)
        
        return validation_results
    
    def preprocess_dataset(self, 
                          handle_missing: str = 'drop',
                          remove_duplicates: bool = True,
                          normalize: bool = False) -> pd.DataFrame:
        """
        Preprocess dataset
        
        Args:
            handle_missing: How to handle missing values ('drop', 'fill_mean', 'fill_median')
            remove_duplicates: Whether to remove duplicate rows
            normalize: Whether to normalize numerical features
            
        Returns:
            Preprocessed DataFrame
        """
        if self.dataset is None:
            raise ValueError("No dataset loaded")
        
        if self.logger:
            self.logger.log_event("preprocessing_started", {
                "handle_missing": handle_missing,
                "remove_duplicates": remove_duplicates,
                "normalize": normalize
            })
        
        df = self.dataset.copy()
        original_rows = len(df)
        
        # Handle missing values
        if handle_missing == 'drop':
            df = df.dropna()
        elif handle_missing == 'fill_mean':
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
        elif handle_missing == 'fill_median':
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
        
        # Remove duplicates
        if remove_duplicates:
            df = df.drop_duplicates()
        
        # Normalize numerical features
        if normalize:
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            # Exclude label column if present
            numeric_cols = [col for col in numeric_cols if col.lower() not in ['label', 'target', 'class']]
            
            for col in numeric_cols:
                min_val = df[col].min()
                max_val = df[col].max()
                if max_val > min_val:
                    df[col] = (df[col] - min_val) / (max_val - min_val)
        
        preprocessing_stats = {
            "original_rows": original_rows,
            "final_rows": len(df),
            "rows_removed": original_rows - len(df)
        }
        
        self.dataset = df
        self.metadata["preprocessing"] = preprocessing_stats
        
        if self.logger:
            self.logger.log_event("preprocessing_completed", preprocessing_stats)
        
        return df
    
    def split_dataset(self, 
                     test_size: float = 0.2,
                     val_size: float = 0.1,
                     random_state: int = 42,
                     stratify_column: Optional[str] = None) -> Dict[str, Tuple[pd.DataFrame, pd.DataFrame]]:
        """
        Split dataset into train, validation, and test sets
        
        Args:
            test_size: Proportion of test set
            val_size: Proportion of validation set
            random_state: Random seed for reproducibility
            stratify_column: Column to use for stratified splitting
            
        Returns:
            Dictionary with train, val, test splits
        """
        if self.dataset is None:
            raise ValueError("No dataset loaded")
        
        from sklearn.model_selection import train_test_split
        
        df = self.dataset.copy()
        
        # Separate features and labels
        if stratify_column and stratify_column in df.columns:
            stratify = df[stratify_column]
        else:
            stratify = None
        
        # First split: train+val vs test
        train_val, test = train_test_split(
            df, 
            test_size=test_size, 
            random_state=random_state,
            stratify=stratify
        )
        
        # Second split: train vs val
        val_ratio = val_size / (1 - test_size)
        if stratify_column and stratify_column in train_val.columns:
            stratify_train_val = train_val[stratify_column]
        else:
            stratify_train_val = None
        
        train, val = train_test_split(
            train_val,
            test_size=val_ratio,
            random_state=random_state,
            stratify=stratify_train_val
        )
        
        split_info = {
            "train_size": len(train),
            "val_size": len(val),
            "test_size": len(test),
            "train_ratio": len(train) / len(df),
            "val_ratio": len(val) / len(df),
            "test_ratio": len(test) / len(df)
        }
        
        self.metadata["split"] = split_info
        
        if self.logger:
            self.logger.log_event("dataset_split", split_info)
        
        return {
            "train": train,
            "val": val,
            "test": test,
            "info": split_info
        }
    
    def save_processed_dataset(self, df: pd.DataFrame, filename: str, version: Optional[str] = None):
        """
        Save processed dataset with versioning
        
        Args:
            df: DataFrame to save
            filename: Output filename
            version: Version identifier (auto-generated if None)
        """
        if version is None:
            version = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save to processed directory
        output_path = self.data_dir / "processed" / f"{filename}_{version}.csv"
        df.to_csv(output_path, index=False)
        
        # Save version metadata
        version_metadata = {
            "version": version,
            "filename": filename,
            "filepath": str(output_path),
            "created_at": datetime.now().isoformat(),
            "rows": len(df),
            "columns": len(df.columns),
            "file_hash": self._calculate_file_hash(output_path)
        }
        
        version_file = self.data_dir / "versions" / f"{filename}_{version}_metadata.json"
        with open(version_file, 'w') as f:
            json.dump(version_metadata, f, indent=2)
        
        self.version_history.append(version_metadata)
        
        if self.logger:
            self.logger.log_event("dataset_saved", version_metadata)
        
        return output_path
    
    def get_dataset_info(self) -> Dict:
        """Get comprehensive dataset information"""
        if self.dataset is None:
            return {"status": "No dataset loaded"}
        
        info = {
            "shape": self.dataset.shape,
            "columns": list(self.dataset.columns),
            "dtypes": self.dataset.dtypes.astype(str).to_dict(),
            "missing_values": self.dataset.isnull().sum().to_dict(),
            "memory_usage": f"{self.dataset.memory_usage(deep=True).sum() / 1024**2:.2f} MB",
            "metadata": self.metadata
        }
        
        # Add statistical summary for numeric columns
        numeric_cols = self.dataset.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            info["statistics"] = self.dataset[numeric_cols].describe().to_dict()
        
        return info
    
    def _calculate_file_hash(self, filepath: Path) -> str:
        """Calculate SHA256 hash of file for versioning"""
        sha256_hash = hashlib.sha256()
        with open(filepath, "rb") as f:
            for byte_block in iter(lambda: f.read(4096), b""):
                sha256_hash.update(byte_block)
        return sha256_hash.hexdigest()
    
    def get_version_history(self) -> List[Dict]:
        """Get version history of processed datasets"""
        return self.version_history
    
    def export_metadata(self, output_path: str):
        """Export dataset metadata to JSON"""
        output_path = Path(output_path)
        with open(output_path, 'w') as f:
            json.dump(self.metadata, f, indent=2)
        
        if self.logger:
            self.logger.log_event("metadata_exported", {"output_path": str(output_path)})
        
        return output_path

