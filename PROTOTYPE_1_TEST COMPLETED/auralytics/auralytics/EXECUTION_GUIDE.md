# 🚀 AURALYTICS - COMPLETE EXECUTION GUIDE

## Table of Contents
1. [System Requirements](#system-requirements)
2. [Installation](#installation)
3. [Layer 1: Model Training](#layer-1-model-training)
4. [Layer 2: Forensic Analysis](#layer-2-forensic-analysis)
5. [Complete Workflow](#complete-workflow)
6. [Troubleshooting](#troubleshooting)

---

## System Requirements

### Minimum Requirements
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Storage**: 2GB free space
- **OS**: Windows, Linux, or macOS

### Required Python Packages
```
numpy
librosa
soundfile
scipy
matplotlib
pandas
scikit-learn
```

### Optional (for enhanced features)
```
lightgbm          # ML model training (Layer 1)
xgboost           # Alternative ML model
SpeechRecognition # Advanced transcription
reportlab         # PDF report generation
```

---

## Installation

### Step 1: Navigate to Project Directory

```powershell
# Windows PowerShell
cd "C:\Users\Harees raja\Desktop\IBM HACKATHON\auralytics"
```

```bash
# Linux/Mac
cd /path/to/auralytics
```

### Step 2: Install Dependencies

**Minimum Installation (Layer 2 only):**
```bash
pip install numpy librosa soundfile scipy matplotlib pandas scikit-learn
```

**Full Installation (Layer 1 + Layer 2):**
```bash
pip install -r requirements.txt
```

**Verify Installation:**
```bash
python -c "import numpy, librosa, pandas; print('✅ Installation successful!')"
```

---

## Layer 1: Model Training

### Overview
Layer 1 trains machine learning models to detect audio deepfakes and tampering.

### Quick Demo (Synthetic Data)

```bash
python demo_layer1.py
```

**What it does:**
- Generates synthetic dataset (1000 samples, 50 features)
- Trains LightGBM model (or Random Forest fallback)
- Evaluates model performance
- Registers model in registry
- Shows complete training pipeline

**Expected Output:**
```
✅ LAYER 1 DEMO COMPLETE!
📊 Summary:
   Dataset: 1000 samples, 50 features
   Model: demo_detector_20250115_143022
   Test Accuracy: 0.8450
   Test F1: 0.8449
```

### Training with Real Dataset

#### Option 1: Pre-extracted Features

If you have a CSV with pre-extracted features:

```bash
python train_model.py --dataset combined_features_final.csv \
                      --model-name auralytics_detector \
                      --model-type lightgbm \
                      --label-column label
```

**Dataset Format:**
```csv
feature_1,feature_2,...,feature_n,label
0.123,0.456,...,0.789,0
0.234,0.567,...,0.890,1
```
- `label`: 0 = authentic, 1 = tampered/deepfake

#### Option 2: Raw Audio Files

If you have raw audio files:

```python
from layer1.feature_extractor import FeatureExtractor

extractor = FeatureExtractor()

# Extract features from directory
# Assumes filenames: authentic_001.wav, tampered_002.wav
df = extractor.extract_features_from_directory(
    directory="audio_dataset/",
    label_from_filename=True
)

# Save for training
df.to_csv("extracted_features.csv", index=False)
```

Then train:
```bash
python train_model.py --dataset extracted_features.csv
```

### Training Parameters

```bash
python train_model.py \
    --dataset DATASET_PATH \           # Path to CSV dataset
    --model-name MODEL_NAME \          # Name for the model
    --model-type {lightgbm|xgboost|random_forest|logistic} \
    --test-size 0.2 \                  # Test set proportion
    --val-size 0.1 \                   # Validation set proportion
    --label-column label \             # Label column name
    --output-dir models                # Output directory
```

### Training Output

After training, you'll get:

1. **Model File**: `models/active/auralytics_detector_YYYYMMDD_HHMMSS.pkl`
2. **Metadata**: `models/metadata/auralytics_detector_YYYYMMDD_HHMMSS_metadata.json`
3. **Model Card**: `models/metadata/auralytics_detector_YYYYMMDD_HHMMSS_card.json`
4. **Audit Trail**: `models/metadata/auralytics_detector_YYYYMMDD_HHMMSS_audit.json`

### Verifying Trained Model

```python
from layer1.model_registry import ModelRegistry

registry = ModelRegistry(registry_dir="models")

# List all models
models = registry.list_models()
print(f"Total models: {len(models)}")

# Get best model
model, metadata = registry.get_best_model("auralytics_detector", metric="val_f1")
print(f"Best model: {metadata['model_id']}")
print(f"F1 Score: {metadata['metrics']['val_f1']:.4f}")
```

---

## Layer 2: Forensic Analysis

### Quick Demo

```bash
python demo.py
```

**What it does:**
- Generates synthetic audio
- Runs all modules (G, R1, R2, R3, R4)
- Creates visualizations
- Generates forensic report

### Analyzing Real Audio

#### Command Line Interface

**Basic Analysis:**
```bash
python main.py --audio evidence.wav
```

**With Reference Audio (for speaker verification):**
```bash
python main.py --audio evidence.wav --reference suspect_voice.wav
```

**With Case ID:**
```bash
python main.py --audio evidence.wav --case-id CASE_2025_001
```

**Noisy Audio:**
```bash
python main.py --audio noisy_evidence.wav --noisy
```

**Specify Output Format:**
```bash
python main.py --audio evidence.wav --output-format pdf
```

#### Interactive Mode

```bash
python main.py
```

Then follow the prompts:
```
🎙️  AURALYTICS - Forensic Audio Analysis System
Enter audio file path: evidence.wav
Enter reference audio path (optional): suspect_voice.wav
Enter case ID (optional): CASE_001
Is the audio noisy? (y/n): n
```

#### Python API

```python
from core.auralytics_core import AuralyticsCore

# Initialize
core = AuralyticsCore(case_id="CASE_001")

# Run full analysis
results = core.run_full_analysis(
    audio_path="evidence.wav",
    reference_audio_path="suspect_voice.wav",  # Optional
    noisy=False
)

# Access results
print(f"Speaker Match: {results['speaker_verification']['match']}")
print(f"Transcription: {results['transcription']['text']}")
print(f"Tampering Verdict: {results['tampering_detection']['verdict']}")
```

### Output Files

After analysis, check:

1. **Reports**: `outputs/reports/`
   - `forensic_report_CASE_ID.json`
   - `forensic_report_CASE_ID.txt`
   - `forensic_report_CASE_ID.pdf` (if reportlab installed)

2. **Visualizations**: `outputs/graphs/`
   - `tampering_timeline_*.png`
   - `confidence_map_*.png`
   - `waveform_*.png`
   - `spectrogram_*.png`

3. **Transcripts**: `outputs/transcripts/`
   - `transcript_CASE_ID.txt`
   - `transcript_CASE_ID.json`

---

## Complete Workflow

### End-to-End Example

```bash
# 1. Train ML model (Layer 1)
python train_model.py --dataset combined_features_final.csv

# 2. Verify model is registered
python -c "from layer1.model_registry import ModelRegistry; \
           r = ModelRegistry(); \
           print(f'Models: {len(r.list_models())}')"

# 3. Run forensic analysis (Layer 2)
python main.py --audio evidence.wav --case-id CASE_001

# 4. Check outputs
ls outputs/reports/
ls outputs/graphs/
```

### Workflow Diagram

```
┌─────────────────────────────────────────────────────────┐
│  STEP 1: Prepare Dataset                                │
│  - Collect audio samples (authentic + tampered)         │
│  - Extract features OR use pre-extracted CSV            │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│  STEP 2: Train Model (Layer 1)                          │
│  python train_model.py --dataset data.csv               │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│  STEP 3: Verify Model                                   │
│  - Check models/ directory                              │
│  - Review model card and metrics                        │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│  STEP 4: Analyze Evidence (Layer 2)                     │
│  python main.py --audio evidence.wav                    │
│  - R3 automatically uses trained ML model               │
└─────────────────────────────────────────────────────────┘
                        ↓
┌─────────────────────────────────────────────────────────┐
│  STEP 5: Review Results                                 │
│  - Check outputs/reports/ for forensic report           │
│  - Review outputs/graphs/ for visualizations            │
│  - Examine audit trail for chain of custody             │
└─────────────────────────────────────────────────────────┘
```

---

## Troubleshooting

### Common Issues

#### 1. "Module not found" Error

**Problem:**
```
ModuleNotFoundError: No module named 'librosa'
```

**Solution:**
```bash
pip install librosa soundfile
```

#### 2. LightGBM Not Installed

**Problem:**
```
⚠️  LightGBM not installed, falling back to Random Forest
```

**Solution:**
```bash
pip install lightgbm
```

**Note:** System automatically uses Random Forest as fallback.

#### 3. Dataset Not Found

**Problem:**
```
❌ Dataset not found: combined_features_final.csv
```

**Solution:**
- Verify file path is correct
- Use absolute path: `python train_model.py --dataset "C:\path\to\data.csv"`
- Or run demo: `python demo_layer1.py`

#### 4. No Trained Model Found

**Problem:**
```
⚠️  No trained ML model found. Using rule-based detection only.
```

**Solution:**
- Train a model first: `python train_model.py --dataset data.csv`
- Or disable ML model: Edit `config.py` and set `use_ml_model: False`

#### 5. Audio File Not Supported

**Problem:**
```
❌ Unsupported audio format
```

**Solution:**
- Convert to WAV: Use Audacity or ffmpeg
- Supported formats: .wav, .mp3, .flac, .ogg, .m4a

---

## Next Steps

### For HYPERNOVA 2025 Demo

1. **Prepare Demo Dataset**
   - Collect 100-200 audio samples
   - Mix of authentic and tampered/deepfake
   - Extract features or use raw audio

2. **Train Model**
   ```bash
   python train_model.py --dataset demo_dataset.csv
   ```

3. **Prepare Demo Evidence**
   - Select 3-5 interesting audio samples
   - Include: authentic, tampered, deepfake

4. **Run Live Demo**
   ```bash
   python main.py --audio demo_evidence.wav --case-id HYPERNOVA_DEMO
   ```

5. **Show Results**
   - Display forensic report
   - Show tampering timeline visualization
   - Explain ML model predictions
   - Demonstrate audit trail

### Advanced Usage

- **Model Comparison**: Compare multiple trained models
- **Hyperparameter Tuning**: Optimize model performance
- **Custom Features**: Add domain-specific audio features
- **Batch Processing**: Analyze multiple files
- **API Integration**: Build REST API for web interface

---

## Support

For detailed documentation:
- **Layer 1**: See [LAYER1_README.md](LAYER1_README.md)
- **Layer 2**: See [README.md](README.md)
- **Architecture**: See [ARCHITECTURE.md](ARCHITECTURE.md)

---

**System Status:** ✅ FULLY OPERATIONAL

**Layers:** Layer 1 (ML Training) + Layer 2 (Forensic Workflow)

**Ready for:** Training, Analysis, and Deployment

