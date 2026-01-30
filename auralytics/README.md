# 🎙️ Auralytics - Modular AI Forensic Audio Analyst

**Version:** 2.0.0 (with Layer 1 ML Integration)
**Author:** IBM Hackathon Team
**License:** MIT

---

## 📋 Overview

**Auralytics** is a **2-tier intelligent system** designed for **forensic audio analysis**. It combines machine learning-powered detection (Layer 1) with comprehensive forensic workflow analysis (Layer 2) to provide state-of-the-art audio evidence examination.

### Key Features

✅ **2-Tier Architecture** - Layer 1 (ML Training) + Layer 2 (Forensic Workflow)
✅ **ML-Powered Detection** - Trained models for deepfake and tampering detection
✅ **Speaker Verification** - Identity verification with mimicry and AI-clone detection
✅ **Advanced Transcription** - Speech-to-text with noise handling and disfluency detection
✅ **Tampering Detection** - ML + rule-based timeline visualization
✅ **Forensic Reports** - Professional JSON, text, and PDF reports
✅ **Model Versioning** - Complete model registry with governance
✅ **AI Integration** - Placeholders for IBM Granite, RAG, and Watsonx.governance
✅ **Audit Trail** - Complete chain of custody and governance tracking

---

## 🏗️ System Architecture

### 2-Tier Layered System

```
┌─────────────────────────────────────────────────────────────┐
│  LAYER 1: Model Training & Data Intelligence               │
│  (The "Learning Core")                                      │
├─────────────────────────────────────────────────────────────┤
│  • DatasetManager    → Load, validate, preprocess datasets  │
│  • FeatureExtractor  → Extract 100+ audio features          │
│  • ModelTrainer      → Train ML models (LightGBM, XGBoost)  │
│  • ModelRegistry     → Version control & metadata tracking  │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  LAYER 2: Forensic Workflow Intelligence                   │
│  (The "Analysis Core")                                      │
├─────────────────────────────────────────────────────────────┤
│  • G Module          → Audio preprocessing & data sharing   │
│  • R1 Module         → Speaker verification & mimicry       │
│  • R2 Module         → Speech-to-text transcription         │
│  • R3 Module         → Tampering detection (ML-powered)     │
│  • R4 Module         → Forensic report generation           │
└─────────────────────────────────────────────────────────────┘
                            ↓
┌─────────────────────────────────────────────────────────────┐
│  META LAYERS: Cross-Functional Intelligence                │
├─────────────────────────────────────────────────────────────┤
│  • IBM Granite       → Explainable AI reasoning             │
│  • RAG               → Context retrieval & augmentation     │
│  • Watsonx.gov       → Audit trail & compliance             │
└─────────────────────────────────────────────────────────────┘
```

### Directory Structure

```
auralytics/
├── layer1/                    # Layer 1: Model Training
│   ├── dataset_manager.py     # Dataset loading & preprocessing
│   ├── feature_extractor.py   # Audio feature extraction
│   ├── model_trainer.py       # ML model training
│   └── model_registry.py      # Model versioning & metadata
├── core/                      # Layer 2: Central control
│   ├── general_module.py      # G: Audio preprocessing & data sharing
│   ├── auralytics_core.py     # Central orchestrator
│   └── ai_integrations.py     # IBM Granite, RAG, Watsonx placeholders
├── modules/                   # Layer 2: Analysis modules
│   ├── r1_speaker_verification.py   # R1: Speaker identity & mimicry detection
│   ├── r2_transcription.py          # R2: Speech-to-text transcription
│   ├── r3_tampering_detection.py    # R3: ML-powered tampering detection
│   └── r4_report_generator.py       # R4: Forensic report generation
├── utils/                     # Helper functions
│   ├── audio_utils.py         # Audio processing utilities
│   ├── visualization_utils.py # Forensic visualizations
│   └── logging_utils.py       # Logging and audit trail
├── models/                    # Trained ML models
│   ├── active/                # Active models
│   ├── archive/               # Archived models
│   └── metadata/              # Model metadata & cards
├── outputs/                   # Generated outputs
│   ├── reports/               # JSON, text, PDF reports
│   ├── graphs/                # Visualizations
│   └── transcripts/           # Transcription files
├── data/                      # Input audio files & datasets
├── config.py                  # System configuration
├── main.py                    # Layer 2 pipeline script
├── train_model.py             # Layer 1 training script
├── demo_layer1.py             # Layer 1 demo
└── requirements.txt           # Python dependencies
```

---

## 🚀 Quick Start

### 1. Installation

```bash
# Clone or navigate to the project directory
cd auralytics

# Install dependencies
pip install -r requirements.txt

# Optional: Install ML libraries for Layer 1
pip install lightgbm xgboost
```

### 2. Layer 1: Train ML Models (Optional but Recommended)

Train deepfake detection models on your dataset:

```bash
# Train model with your dataset
python train_model.py --dataset combined_features_final.csv \
                      --model-name auralytics_detector \
                      --model-type lightgbm

# Or run Layer 1 demo with synthetic data
python demo_layer1.py
```

**What this does:**
- Loads and preprocesses your dataset
- Trains ML model for tampering/deepfake detection
- Evaluates model performance
- Registers model with version control
- Makes model available to Layer 2 (R3 module)

**See [LAYER1_README.md](LAYER1_README.md) for detailed Layer 1 documentation.**

### 3. Layer 2: Forensic Analysis

#### Command Line Mode

```bash
# Full analysis with reference audio
python main.py --audio evidence.wav --reference reference.wav

# Analysis without reference (speaker analysis only)
python main.py --audio evidence.wav

# Specify case ID and output format
python main.py --audio evidence.wav --case-id CASE_001 --output-format pdf

# Use noisy environment transcription
python main.py --audio noisy_evidence.wav --noisy
```

#### Interactive Mode

```bash
# Run without arguments for interactive mode
python main.py
```

### 3. Python API Usage

```python
from core.auralytics_core import AuralyticsCore

# Initialize system
core = AuralyticsCore(case_id="CASE_001")

# Run full analysis
results = core.run_full_analysis(
    audio_path="evidence.wav",
    reference_audio_path="reference.wav",  # Optional
    output_format="both"
)

# Or run modules individually
core.ingest_audio("evidence.wav", preprocess=True)
r1_result = core.run_speaker_verification("reference.wav")
r2_result = core.run_transcription(noisy=False)
r3_result = core.run_tampering_detection()
r4_result = core.generate_report(output_format="both")
```

---

## 🧩 Module Details

### **G - General Module**

**Purpose:** Central preprocessing and data management

**Functions:**
- Audio loading and validation
- Denoising and normalization
- Metadata extraction
- Audio segmentation
- Data sharing across modules

---

### **R1 - Speaker Identity Verification**

**Purpose:** Verify speaker identity and detect mimicry/AI cloning

**Submodules:**
- **R1.1:** Reference audio input
- **R1.2:** Evidence audio input
- **R1.3:** Mimicry identification
  - **R1.3.1:** Feature extraction (MFCC, pitch, formants)
  - **R1.3.2:** Voice comparison

**Outputs:**
- Similarity score (0-100%)
- Mimicry likelihood
- Verdict: AUTHENTIC_SPEAKER, POSSIBLE_MIMICRY, DIFFERENT_SPEAKER, POSSIBLE_AI_SYNTHESIS
- Visual comparison graphs

---

### **R2 - Transcription**

**Purpose:** Convert speech to text with quality analysis

**Submodules:**
- **R2.1:** Standard transcription (clean audio)
- **R2.2:** Noisy environment transcription

**Outputs:**
- Full transcript with timestamps
- Word-level confidence scores
- Disfluency detection (um, uh, repetitions)
- Audio quality metrics (SNR)

---

### **R3 - Tampering Detection**

**Purpose:** Detect audio edits, splicing, and AI-generated content

**Submodules:**
- **R3.1:** Timeline visualization
- **R3.2:** Timecode marking
- **R3.3:** Confidence mapping

**Outputs:**
- Timeline graph (green=authentic, red=tampered)
- Segment-by-segment analysis
- Overall tampering percentage
- Verdict: AUTHENTIC, MINOR_TAMPERING, PARTIALLY_TAMPERED, HEAVILY_TAMPERED

---

### **R4 - Forensic Report Generator**

**Purpose:** Compile comprehensive forensic reports

**Outputs:**
- **JSON Report:** Structured data for integration
- **Text Report:** Human-readable findings
- **PDF Report:** Professional forensic document
- Executive summary
- Detailed findings
- AI reasoning explanation
- Governance audit trail

---

## 🤖 AI Integration

### IBM Granite (Explainable AI Reasoning)

```python
# Enable in config.py
GRANITE_CONFIG = {
    "enabled": True,
    "api_endpoint": "https://api.ibm.com/granite/v1",
    "api_key": "your_api_key",
    "model": "granite-forensic-reasoning-v1"
}
```

Granite provides human-readable explanations of forensic findings.

### RAG (Retrieval-Augmented Generation)

```python
# Enable in config.py
RAG_CONFIG = {
    "enabled": True,
    "vector_db": "chroma",  # or "pinecone", "weaviate"
    "collection_name": "forensic_voice_profiles"
}
```

RAG retrieves contextual information from voice profile databases.

### Watsonx.governance

```python
# Enable in config.py
WATSONX_GOVERNANCE_CONFIG = {
    "enabled": True,
    "api_endpoint": "https://api.ibm.com/watsonx/governance/v1",
    "api_key": "your_api_key",
    "project_id": "auralytics-forensic-audio"
}
```

Watsonx tracks complete audit trail for legal compliance.

---

## 📊 Output Examples

### JSON Report Structure

```json
{
  "report_metadata": {
    "case_id": "CASE_20250511_123456",
    "generated_at": "2025-11-05T12:34:56",
    "system": {
      "name": "Auralytics",
      "version": "1.0.0"
    }
  },
  "analysis_results": {
    "speaker_verification": {
      "verdict": "AUTHENTIC_SPEAKER",
      "similarity_score": 0.87,
      "confidence": 0.92
    },
    "transcription": {
      "text": "Full transcript...",
      "word_count": 150,
      "confidence": 0.85
    },
    "tampering_detection": {
      "verdict": "AUTHENTIC",
      "overall_confidence": 0.91,
      "tampered_percentage": 2.3
    }
  }
}
```

---

## ⚙️ Configuration

Edit `config.py` to customize:

- Audio processing settings (sample rate, formats)
- Module thresholds (similarity, confidence)
- AI integration endpoints
- Output directories
- Logging levels

---

## 🧪 Testing

```bash
# Create a test audio file (requires sample audio)
python main.py --audio data/test_audio.wav --case-id TEST_001

# Check outputs
ls outputs/reports/TEST_001_report.*
ls outputs/graphs/
ls outputs/transcripts/
```

---

## 📝 Command Line Options

```
--audio PATH              Path to audio evidence file (required)
--reference PATH          Path to reference audio for speaker verification
--case-id ID              Case identifier (auto-generated if not provided)
--output-format FORMAT    Report format: json, pdf, or both (default: both)
--noisy                   Use noisy environment transcription mode
--skip-speaker-verification   Skip R1 module
--skip-transcription      Skip R2 module
--skip-tampering          Skip R3 module
```

---

## 🔧 Troubleshooting

### Missing Dependencies

```bash
pip install librosa soundfile matplotlib
```

### Audio File Not Supported

Supported formats: WAV, MP3, FLAC, OGG, M4A

Convert using:
```bash
ffmpeg -i input.mp4 -ar 16000 -ac 1 output.wav
```

### PDF Generation Failed

Install reportlab:
```bash
pip install reportlab
```

---

## 🤝 Contributing

This is a hackathon project. For production use:

1. Integrate real ASR models (Whisper, Wav2Vec2)
2. Add deep learning models for tampering detection
3. Connect to IBM Granite and Watsonx APIs
4. Implement vector database for RAG
5. Add comprehensive test suite
6. Enhance UI with Streamlit or web interface

---

## 📄 License

MIT License - See LICENSE file for details

---

## 🙏 Acknowledgments

- IBM Hackathon Team
- IBM Granite AI
- IBM Watsonx.governance
- Open source audio processing libraries

---

## 📧 Contact

For questions or support, contact the development team.

---

**Built with ❤️ for forensic audio analysis**

