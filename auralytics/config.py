"""
Auralytics Configuration File
Central configuration for all modules and system settings
"""

import os
from pathlib import Path

# Load environment variables
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # dotenv not required, will use system environment

# Base directories
BASE_DIR = Path(__file__).parent
DATA_DIR = BASE_DIR / "data"
OUTPUTS_DIR = BASE_DIR / "outputs"
REPORTS_DIR = OUTPUTS_DIR / "reports"
GRAPHS_DIR = OUTPUTS_DIR / "graphs"
TRANSCRIPTS_DIR = OUTPUTS_DIR / "transcripts"
MODELS_DIR = BASE_DIR / "models"

# Ensure directories exist
for directory in [DATA_DIR, OUTPUTS_DIR, REPORTS_DIR, GRAPHS_DIR, TRANSCRIPTS_DIR, MODELS_DIR]:
    directory.mkdir(parents=True, exist_ok=True)

# Audio processing settings
AUDIO_CONFIG = {
    "sample_rate": 16000,  # Standard for speech processing
    "channels": 1,  # Mono
    "bit_depth": 16,
    "supported_formats": [".wav", ".mp3", ".flac", ".ogg", ".m4a"],
    "max_duration_seconds": 3600,  # 1 hour max
}

# Speaker verification settings (R1)
SPEAKER_VERIFICATION_CONFIG = {
    "embedding_model": "speechbrain/spkrec-ecapa-voxceleb",  # Placeholder
    "similarity_threshold": 0.75,  # Confidence threshold for match
    "mimicry_threshold": 0.65,  # Lower threshold indicates possible mimicry
    "feature_extraction": {
        "n_mfcc": 40,
        "n_fft": 2048,
        "hop_length": 512,
        "n_mels": 128,
    },
}

# Transcription settings (R2)
TRANSCRIPTION_CONFIG = {
    "model_standard": "openai/whisper-base",  # Placeholder for clean audio
    "model_noisy": "openai/whisper-medium",  # Placeholder for noisy audio
    "language": "en",
    "task": "transcribe",
    "return_timestamps": True,
    "word_timestamps": True,
    "noise_threshold_db": -40,  # dB threshold to classify as noisy
}

# Tampering detection settings (R3)
TAMPERING_DETECTION_CONFIG = {
    "window_size_ms": 100,  # Analysis window in milliseconds
    "overlap_ratio": 0.5,
    "confidence_threshold": 0.7,  # Threshold for tampered vs authentic
    "spectral_features": ["spectral_centroid", "spectral_rolloff", "zero_crossing_rate"],
    "deep_fake_model": "placeholder_deepfake_detector",  # AI-generated audio detector
    "use_ml_model": True,  # Use Layer 1 trained ML model
    "ml_model_path": str(MODELS_DIR / "active"),  # Path to trained models
}

# Report generation settings (R4)
REPORT_CONFIG = {
    "format": ["json", "pdf"],
    "include_visualizations": True,
    "include_metadata": True,
    "include_chain_of_custody": True,
    "pdf_template": "forensic_report_template.html",
}

# Note: IBM AI Integration configs moved to Meta Layers section below

# Logging settings
LOGGING_CONFIG = {
    "level": "INFO",
    "format": "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    "file": OUTPUTS_DIR / "auralytics.log",
    "console": True,
}

# Visualization settings
VISUALIZATION_CONFIG = {
    "dpi": 300,
    "figure_size": (12, 6),
    "color_authentic": "#2ecc71",  # Green
    "color_tampered": "#e74c3c",  # Red
    "color_uncertain": "#f39c12",  # Orange
    "waveform_color": "#3498db",  # Blue
    "spectrogram_cmap": "viridis",
}

# Layer 1 (Model Training) settings
LAYER1_CONFIG = {
    "models_dir": str(MODELS_DIR),
    "default_model_type": "lightgbm",
    "test_size": 0.2,
    "val_size": 0.1,
    "random_state": 42,
    "feature_extraction": {
        "sample_rate": 16000,
        "n_mfcc": 13,
        "n_fft": 2048,
        "hop_length": 512,
    },
}

# Meta Layers Configuration

# IBM Granite AI - Explainable AI Reasoning
GRANITE_CONFIG = {
    "enabled": None,  # Auto-detect from environment if None
    "api_endpoint": os.getenv("IBM_GRANITE_URL", ""),
    "api_key": os.getenv("IBM_GRANITE_API_KEY", ""),
    "project_id": os.getenv("IBM_GRANITE_PROJECT_ID", ""),
    "space_id": os.getenv("IBM_GRANITE_SPACE_ID", ""),  # IBM Watsonx.ai Space ID
    "model": "ibm/granite-3-8b-instruct",  # IBM Watsonx.ai model
    "temperature": 0.6,  # Lower = more deterministic
    "max_tokens": 512,
    "top_p": 0.9,
    "timeout": 60,  # API timeout in seconds
}

# RAG (Retrieval-Augmented Generation) Configuration
RAG_CONFIG = {
    "enabled": False,  # Set to True when vector DB is configured
    "vector_db": "chroma",  # Options: chroma, pinecone, weaviate
    "collection_name": "forensic_voice_profiles",
    "db_path": str(BASE_DIR / "vector_db"),
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "embedding_dimension": 384,
    "similarity_threshold": 0.7,
    "top_k_results": 5,
}

# Watsonx.governance Configuration
WATSONX_GOVERNANCE_CONFIG = {
    "enabled": None,  # Auto-detect from environment if None
    "api_endpoint": os.getenv("IBM_GOV_URL", ""),
    "api_key": os.getenv("IBM_GOV_API_KEY", ""),
    "project_id": os.getenv("IBM_GOV_PROJECT_ID", "auralytics-forensic-audio"),
    "audit_log_path": str(BASE_DIR / "audit_logs"),
    "export_format": "json",  # Options: json, csv
    "compliance_frameworks": ["GENERAL", "GDPR", "HIPAA", "SOC2"],
    "retention_days": 365,  # Audit log retention period
    "log_level": "INFO",
    "track_events": [
        "audio_ingestion",
        "preprocessing",
        "speaker_verification",
        "transcription",
        "tampering_detection",
        "report_generation",
    ],
}

# Alias for backward compatibility
WATSONX_CONFIG = WATSONX_GOVERNANCE_CONFIG

# System metadata
SYSTEM_METADATA = {
    "version": "2.0.0",  # Updated with Layer 1 integration and Meta Layers
    "name": "Auralytics",
    "description": "Modular AI Forensic Audio Analyst with ML-powered Detection",
    "author": "IBM Hackathon Team",
    "license": "MIT",
    "layers": {
        "layer1": "Model Training & Data Intelligence",
        "layer2": "Forensic Workflow Intelligence",
        "meta": "AI Reasoning, RAG, Governance (IBM Granite, RAG, Watsonx)"
    },
    "meta_layers": {
        "granite": bool(GRANITE_CONFIG["api_endpoint"] and GRANITE_CONFIG["api_key"] and GRANITE_CONFIG["project_id"]),
        "rag": RAG_CONFIG["enabled"],
        "watsonx": bool(WATSONX_GOVERNANCE_CONFIG["api_endpoint"] and WATSONX_GOVERNANCE_CONFIG["api_key"])
    }
}

