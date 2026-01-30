# 🧠 LAYER 1: Model Training & Data Intelligence

## Overview

Layer 1 is the **"Learning Core"** of Auralytics, responsible for training, evaluating, and managing machine learning models that detect audio deepfakes, tampering, and AI-generated content.

## Architecture

```
Layer 1 (Model Training & Data Intelligence)
├── DatasetManager      → Load, validate, preprocess datasets
├── FeatureExtractor    → Extract 100+ audio features
├── ModelTrainer        → Train ML models (LightGBM, XGBoost, RF)
└── ModelRegistry       → Version control & metadata tracking
```

## Components

### 1. DatasetManager (`dataset_manager.py`)

Manages forensic audio datasets for training.

**Key Features:**
- CSV dataset loading with validation
- Data preprocessing (missing values, duplicates, normalization)
- Train/validation/test splitting with stratification
- Dataset versioning with SHA256 hashing
- Metadata tracking and export

**Usage:**
```python
from layer1.dataset_manager import DatasetManager

manager = DatasetManager()
df = manager.load_dataset("combined_features_final.csv")
df = manager.preprocess_dataset(handle_missing='drop', remove_duplicates=True)
splits = manager.split_dataset(test_size=0.2, val_size=0.1, stratify_column='label')
```

### 2. FeatureExtractor (`feature_extractor.py`)

Extracts comprehensive audio features for ML training.

**Features Extracted (100+):**
- **MFCCs**: 13 coefficients × 4 statistics (mean, std, min, max) = 52 features
- **Spectral**: Centroid, rolloff, bandwidth, contrast, flatness
- **Temporal**: RMS energy, amplitude statistics, envelope
- **Harmonic/Percussive**: HPSS separation
- **Chroma**: STFT and CQT chroma features
- **Zero Crossing Rate**: Temporal characteristics
- **Metadata**: Duration, sample rate

**Usage:**
```python
from layer1.feature_extractor import FeatureExtractor

extractor = FeatureExtractor()

# From file
features = extractor.extract_all_features("audio.wav")

# From array (for real-time processing)
features = extractor.extract_all_features_from_array(audio_array, sample_rate)

# Batch processing
df = extractor.extract_features_from_directory("audio_dataset/", label_from_filename=True)
```

### 3. ModelTrainer (`model_trainer.py`)

Trains and evaluates ML models for deepfake/tampering detection.

**Supported Models:**
- **LightGBM** (primary, gradient boosting)
- **XGBoost** (alternative gradient boosting)
- **Random Forest** (fallback)
- **Logistic Regression** (baseline)

**Features:**
- Automatic fallback if LightGBM/XGBoost not installed
- Early stopping for gradient boosting
- Comprehensive metrics (accuracy, precision, recall, F1, ROC-AUC)
- Feature importance extraction
- Model persistence (pickle)

**Usage:**
```python
from layer1.model_trainer import ModelTrainer

trainer = ModelTrainer(model_type="lightgbm")

# Train
metrics = trainer.train(X_train, y_train, X_val, y_val)

# Evaluate
test_metrics = trainer.evaluate(X_test, y_test)

# Predict
predictions = trainer.predict(X_new)
probabilities = trainer.predict_proba(X_new)

# Feature importance
importance = trainer.get_feature_importance(top_n=10)

# Save/load
trainer.save_model("model.pkl")
trainer.load_model("model.pkl")
```

### 4. ModelRegistry (`model_registry.py`)

Manages trained models with versioning and metadata.

**Features:**
- Model versioning with timestamps
- Metadata tracking (metrics, hyperparameters, features)
- SHA256 hashing for integrity
- Active/archived model management
- Model comparison
- Model card export for governance

**Usage:**
```python
from layer1.model_registry import ModelRegistry

registry = ModelRegistry(registry_dir="models")

# Register model
metadata = registry.register_model(
    model=trained_model,
    model_name="auralytics_detector",
    model_type="lightgbm",
    metrics={"val_f1": 0.95, "val_accuracy": 0.93},
    hyperparameters={"n_estimators": 100},
    feature_names=feature_list
)

# Load latest model
model, metadata = registry.get_latest_model("auralytics_detector")

# Load best model by metric
model, metadata = registry.get_best_model("auralytics_detector", metric="val_f1")

# List models
models = registry.list_models(status="active")

# Compare models
comparison = registry.compare_models(["model_v1", "model_v2"])

# Archive old model
registry.archive_model("old_model_id")
```

## Training Pipeline

### Complete Training Workflow

Use the `train_model.py` script for end-to-end training:

```bash
python train_model.py --dataset combined_features_final.csv \
                      --model-name auralytics_detector \
                      --model-type lightgbm \
                      --test-size 0.2 \
                      --val-size 0.1 \
                      --label-column label
```

**Pipeline Steps:**
1. **Load Dataset** → DatasetManager loads and validates CSV
2. **Preprocess** → Handle missing values, remove duplicates
3. **Split** → Train/val/test split with stratification
4. **Train** → ModelTrainer trains the model
5. **Evaluate** → Test set evaluation with metrics
6. **Register** → ModelRegistry saves model with metadata
7. **Export** → Model card and audit trail generation

### Training Output

```
📊 Test Results:
   Accuracy: 0.9450
   Precision: 0.9380
   Recall: 0.9520
   F1 Score: 0.9449
   ROC AUC: 0.9780

🔍 Top 10 Important Features:
   1. mfcc_1_mean: 0.1234
   2. spectral_centroid_mean: 0.0987
   3. mfcc_2_std: 0.0856
   ...

💾 Model registered:
   Model ID: auralytics_detector_20250115_143022
   Version: 20250115_143022
   Path: models/active/auralytics_detector_20250115_143022.pkl
```

## Integration with Layer 2

Layer 1 models are automatically integrated into Layer 2's R3 (Tampering Detection) module.

**How it works:**
1. R3 module loads the best/latest model from ModelRegistry
2. For each audio segment, features are extracted using FeatureExtractor
3. ML model predicts authenticity score (0-1)
4. ML score is combined with rule-based scores for final verdict

**Configuration:**
```python
# config.py
TAMPERING_DETECTION_CONFIG = {
    "use_ml_model": True,  # Enable ML model
    "ml_model_path": "models/active",
}
```

**Usage in R3:**
```python
from modules.r3_tampering_detection import TamperingDetectionModule

# Initialize with ML model
r3 = TamperingDetectionModule(use_ml_model=True)

# Detect tampering (automatically uses ML model)
results = r3.detect_tampering(audio, sample_rate)
```

## Dataset Requirements

### Expected Format

CSV file with features and labels:

```csv
feature_1,feature_2,...,feature_n,label
0.123,0.456,...,0.789,0
0.234,0.567,...,0.890,1
...
```

**Label Convention:**
- `0` = Authentic audio
- `1` = Tampered/deepfake audio

### Feature Extraction from Raw Audio

If you have raw audio files instead of pre-extracted features:

```python
from layer1.feature_extractor import FeatureExtractor

extractor = FeatureExtractor()

# Extract features from directory
# Assumes filenames like: authentic_001.wav, tampered_002.wav
df = extractor.extract_features_from_directory(
    directory="audio_dataset/",
    label_from_filename=True  # Extracts label from filename prefix
)

# Save for training
df.to_csv("extracted_features.csv", index=False)
```

## Model Versioning & Governance

### Version Control

Models are automatically versioned with timestamps:
- Format: `{model_name}_{YYYYMMDD_HHMMSS}`
- Example: `auralytics_detector_20250115_143022`

### Metadata Tracking

Each model includes:
- Training metrics (accuracy, F1, ROC-AUC, etc.)
- Hyperparameters
- Feature names and count
- Creation timestamp
- SHA256 hash for integrity
- Status (active/archived)

### Model Card Export

For compliance and governance:

```python
registry.export_model_card("model_id", "model_card.json")
```

Generates comprehensive documentation including:
- Model information
- Intended use
- Performance metrics
- Model details
- Governance metadata

## Performance Optimization

### Hyperparameter Tuning

Customize hyperparameters during training:

```python
trainer = ModelTrainer(model_type="lightgbm")

custom_params = {
    "n_estimators": 200,
    "learning_rate": 0.05,
    "max_depth": 7,
    "num_leaves": 31
}

metrics = trainer.train(X_train, y_train, X_val, y_val, hyperparameters=custom_params)
```

### Feature Selection

Use feature importance to select top features:

```python
importance = trainer.get_feature_importance(top_n=50)
top_features = list(importance.keys())

# Retrain with top features only
X_train_selected = X_train[top_features]
X_val_selected = X_val[top_features]
```

## Troubleshooting

### LightGBM/XGBoost Not Installed

The system automatically falls back to Random Forest:

```
⚠️  LightGBM not installed, falling back to Random Forest
```

To install:
```bash
pip install lightgbm xgboost
```

### Dataset Not Found

Ensure dataset path is correct:
```bash
python train_model.py --dataset path/to/combined_features_final.csv
```

### Label Column Not Found

Specify label column explicitly:
```bash
python train_model.py --dataset data.csv --label-column target
```

## Next Steps

After training models in Layer 1:

1. ✅ Models are automatically available to Layer 2 (R3 module)
2. 🔄 Run forensic analysis with ML-powered detection
3. 📊 Compare model performance using ModelRegistry
4. 🔄 Retrain periodically with new data
5. 📈 Monitor model performance in production

---

**Layer 1 Status:** ✅ COMPLETE

**Integration:** ✅ Connected to Layer 2 (R3 Tampering Detection)

**Ready for:** Model training, evaluation, and deployment

