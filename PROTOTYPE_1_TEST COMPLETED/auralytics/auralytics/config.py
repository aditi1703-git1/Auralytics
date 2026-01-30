"""
Auralytics Configuration File
Central configuration for all modules and system settings
"""

import os
from pathlib import Path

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

# IBM Granite AI settings (Explainable AI Reasoning)
GRANITE_CONFIG = {
    "enabled": False,  # Set to True when API is available
    "api_endpoint": "https://api.ibm.com/granite/v1",  # Placeholder
    "api_key": os.getenv("IBM_GRANITE_API_KEY", ""),
    "model": "granite-forensic-reasoning-v1",
    "temperature": 0.3,  # Lower for more deterministic forensic reasoning
    "max_tokens": 1000,
}

# RAG (Retrieval-Augmented Generation) settings
RAG_CONFIG = {
    "enabled": False,  # Set to True when vector DB is available
    "vector_db": "chroma",  # or "pinecone", "weaviate"
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2",
    "collection_name": "forensic_voice_profiles",
    "top_k_results": 5,
    "similarity_threshold": 0.8,
}

# Watsonx.governance settings (Audit & Traceability)
WATSONX_GOVERNANCE_CONFIG = {
    "enabled": False,  # Set to True when Watsonx is integrated
    "api_endpoint": "https://api.ibm.com/watsonx/governance/v1",  # Placeholder
    "api_key": os.getenv("WATSONX_API_KEY", ""),
    "project_id": "auralytics-forensic-audio",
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
    "enabled": False,  # Set to True when API is available
    "api_endpoint": "",  # e.g., "https://api.watsonx.ai/v1"
    "api_key": "",  # Set your IBM Granite API key
    "model": "granite-forensic-reasoning-v1",
    "temperature": 0.3,  # Lower = more deterministic
    "max_tokens": 1500,
    "top_p": 0.9,
    "timeout": 30,  # API timeout in seconds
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
WATSONX_CONFIG = {
    "enabled": False,  # Set to True when API is available
    "api_endpoint": "",  # e.g., "https://api.watsonx.ai/governance"
    "api_key": "",  # Set your IBM Watsonx API key
    "project_id": "auralytics-forensic-audio",
    "audit_log_path": str(BASE_DIR / "audit_logs"),
    "export_format": "json",  # Options: json, csv
    "compliance_frameworks": ["GENERAL", "GDPR", "HIPAA", "SOC2"],
    "retention_days": 365,  # Audit log retention period
}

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
        "granite": GRANITE_CONFIG["enabled"],
        "rag": RAG_CONFIG["enabled"],
        "watsonx": WATSONX_CONFIG["enabled"]
    }
}

