# 🏗️ Auralytics System Architecture

## Overview

Auralytics is built on a **modular, pipeline-based architecture** where each component operates independently but can share data through a central controller.

---

## System Components

```
┌─────────────────────────────────────────────────────────────────────┐
│                        AURALYTICS CORE                              │
│                    (Central Orchestrator)                           │
└─────────────────────────────────────────────────────────────────────┘
                                 │
                                 │
        ┌────────────────────────┼────────────────────────┐
        │                        │                        │
        ▼                        ▼                        ▼
┌───────────────┐      ┌──────────────────┐     ┌──────────────────┐
│   GENERAL     │      │  AI INTEGRATIONS │     │  UTILITIES       │
│   MODULE (G)  │      │                  │     │                  │
│               │      │  - IBM Granite   │     │  - Audio Utils   │
│  - Load Audio │      │  - RAG Retriever │     │  - Visualization │
│  - Preprocess │      │  - Watsonx Gov   │     │  - Logging       │
│  - Metadata   │      │                  │     │                  │
└───────────────┘      └──────────────────┘     └──────────────────┘
        │
        │ (Provides preprocessed audio & metadata)
        │
        ├──────────────┬──────────────┬──────────────┬──────────────┐
        ▼              ▼              ▼              ▼              ▼
┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐   ┌──────────┐
│    R1    │   │    R2    │   │    R3    │   │    R4    │   │  OUTPUT  │
│ Speaker  │   │  Trans-  │   │ Tampering│   │  Report  │   │  Files   │
│  Verify  │   │ cription │   │ Detection│   │Generator │   │          │
└──────────┘   └──────────┘   └──────────┘   └──────────┘   └──────────┘
```

---

## Module Breakdown

### **General Module (G)**

**Responsibility:** Central data preprocessing and management

**Input:**
- Raw audio file (WAV, MP3, FLAC, etc.)

**Processing:**
1. Load and validate audio
2. Extract metadata (duration, sample rate, codec, timestamps)
3. Denoise audio (spectral gating)
4. Normalize amplitude
5. Calculate quality metrics (SNR)
6. Segment audio if needed

**Output:**
- Preprocessed audio waveform
- Metadata dictionary
- Preprocessing history

**Key Classes:**
- `GeneralModule` - Main preprocessing controller
- `AudioProcessor` - Audio processing utilities

---

### **R1: Speaker Identity Verification**

**Responsibility:** Verify speaker identity and detect mimicry/AI cloning

**Input:**
- Evidence audio (from General Module)
- Reference audio (optional)

**Processing:**

**R1.1 - Reference Audio Input:**
- Load untampered reference sample
- Extract baseline voice characteristics

**R1.2 - Evidence Audio Input:**
- Load suspect/evidence recording
- Extract voice features

**R1.3 - Mimicry Identification:**

**R1.3.1 - Feature Extraction:**
- MFCC (Mel-Frequency Cepstral Coefficients)
- Pitch/F0 (fundamental frequency)
- Formants (spectral peaks)
- Energy/intensity patterns
- Zero-crossing rate
- Chroma features

**R1.3.2 - Voice Comparison:**
- Cosine similarity on MFCC
- Pitch difference analysis
- Spectral centroid comparison
- Energy pattern correlation
- Variance analysis (detect unnatural consistency)
- AI synthesis detection

**Output:**
- Overall similarity score (0-1)
- Similarity breakdown by feature
- Mimicry likelihood (0-1)
- Verdict: AUTHENTIC_SPEAKER, POSSIBLE_MIMICRY, DIFFERENT_SPEAKER, POSSIBLE_AI_SYNTHESIS
- Confidence score
- Visual comparison graph

**Key Classes:**
- `SpeakerVerificationModule`

---

### **R2: Transcription**

**Responsibility:** Convert speech to text with quality analysis

**Input:**
- Audio waveform (from General Module)
- Noisy mode flag

**Processing:**

**R2.1 - Standard Transcription:**
- Use ASR model for clean audio
- Generate word-level timestamps
- Calculate confidence scores

**R2.2 - Noisy Environment Transcription:**
- Apply enhanced denoising
- Use robust ASR model
- Adjust for ambient noise

**Additional Analysis:**
- Detect disfluencies (um, uh, er, repetitions)
- Mark stress indicators
- Calculate SNR
- Identify low-confidence segments

**Output:**
- Full transcript text
- Word count
- Overall confidence score
- Word-level timestamps with confidence
- Disfluency annotations
- Audio quality metrics
- Transcript JSON file

**Key Classes:**
- `TranscriptionModule`

**ASR Integration:**
- Primary: Google Speech Recognition (free tier)
- Fallback: Mock transcription based on voice activity
- Future: Whisper, Wav2Vec2, custom models

---

### **R3: Tampering Detection**

**Responsibility:** Detect audio edits, splicing, and AI-generated content

**Input:**
- Audio waveform (from General Module)

**Processing:**

**Spectral Continuity Analysis:**
- Frame-by-frame spectral feature comparison
- Detect discontinuities (sudden changes)
- Identify splice points

**Noise Inconsistency Detection:**
- Analyze background noise floor
- Detect variance in noise patterns
- Flag inconsistent ambient sound

**AI Artifact Detection:**
- Check for unnatural harmonic structure
- Detect overly consistent patterns
- Identify synthesis artifacts

**R3.1 - Timeline Visualization:**
- Create waveform + spectrogram plot
- Overlay tampered/authentic segments
- Color-code by confidence

**R3.2 - Timecode Marking:**
- Mark start/end of each segment
- Label as authentic or tampered
- Assign confidence scores

**R3.3 - Confidence Mapping:**
- Plot confidence over time
- Calculate statistics (mean, min, max, std)
- Generate confidence graph

**Output:**
- Overall verdict: AUTHENTIC, MINOR_TAMPERING, PARTIALLY_TAMPERED, HEAVILY_TAMPERED
- Overall confidence score
- Tampered percentage
- Segment list with timestamps, labels, confidence
- Confidence map data
- Timeline visualization (PNG)
- Confidence graph (PNG)
- Analysis details (spectral, noise, AI metrics)

**Key Classes:**
- `TamperingDetectionModule`

---

### **R4: Forensic Report Generator**

**Responsibility:** Compile comprehensive forensic reports

**Input:**
- All module outputs (R1, R2, R3)
- General module metadata
- Governance audit trail
- AI explanations (from Granite)

**Processing:**

**Executive Summary:**
- Case information
- Audio metadata
- High-level findings from each module

**Detailed Findings:**
- R1: Speaker verification breakdown
- R2: Full transcript and disfluencies
- R3: Tampering analysis with segments

**AI Forensic Reasoning:**
- Human-readable explanation from IBM Granite
- Reasoning trace
- Recommendations

**Governance Audit Trail:**
- Complete event log
- Chain of custody
- Watsonx.governance integration

**Output Formats:**
- **JSON:** Structured data for integration
- **Text:** Human-readable report
- **PDF:** Professional forensic document

**Output:**
- JSON report path
- Text report path
- PDF report path (if reportlab available)

**Key Classes:**
- `ReportGeneratorModule`

---

## AI Integration Layer

### **IBM Granite (Explainable AI)**

**Purpose:** Generate human-readable forensic explanations

**Integration Points:**
- R4: Report generation
- Converts technical findings to legal language
- Provides reasoning trace

**API Placeholder:**
```python
granite.generate_explanation(analysis_results, context)
```

**Mock Mode:** Generates template explanations when API unavailable

---

### **RAG (Retrieval-Augmented Generation)**

**Purpose:** Retrieve contextual information from knowledge base

**Use Cases:**
- Retrieve speaker voice profiles
- Find similar forensic cases
- Access reference data

**Integration Points:**
- R1: Speaker profile lookup
- R4: Case precedent retrieval

**API Placeholder:**
```python
rag.retrieve_speaker_profile(speaker_id)
rag.retrieve_similar_cases(query, top_k)
```

**Mock Mode:** Returns synthetic profiles when DB unavailable

---

### **Watsonx.governance**

**Purpose:** Audit trail and compliance tracking

**Tracked Events:**
- System initialization
- Audio ingestion
- Preprocessing steps
- Module execution
- Report generation

**Integration Points:**
- All modules via AuralyticsCore
- Automatic event logging

**API Placeholder:**
```python
governance.track_event(event_type, metadata)
governance.get_audit_trail()
governance.generate_compliance_report()
```

**Mock Mode:** Stores events locally when API unavailable

---

## Data Flow

```
1. Audio File Input
   ↓
2. General Module (G)
   - Load & validate
   - Preprocess (denoise, normalize)
   - Extract metadata
   ↓
3. Parallel Module Execution
   ├─→ R1: Speaker Verification
   ├─→ R2: Transcription
   └─→ R3: Tampering Detection
   ↓
4. AI Enhancement
   ├─→ Granite: Generate explanations
   └─→ RAG: Retrieve context
   ↓
5. R4: Report Generation
   - Compile all results
   - Generate JSON/Text/PDF
   ↓
6. Governance Logging
   - Watsonx: Track audit trail
   ↓
7. Output Files
   - Reports (JSON, TXT, PDF)
   - Visualizations (PNG)
   - Transcripts (JSON)
```

---

## File Structure

```
auralytics/
│
├── core/                          # Central control layer
│   ├── __init__.py
│   ├── general_module.py          # G: Preprocessing
│   ├── auralytics_core.py         # Central orchestrator
│   └── ai_integrations.py         # Granite, RAG, Watsonx
│
├── modules/                       # Analysis modules
│   ├── __init__.py
│   ├── r1_speaker_verification.py # R1: Speaker ID
│   ├── r2_transcription.py        # R2: Speech-to-text
│   ├── r3_tampering_detection.py  # R3: Tampering
│   └── r4_report_generator.py     # R4: Reports
│
├── utils/                         # Utilities
│   ├── __init__.py
│   ├── audio_utils.py             # Audio processing
│   ├── visualization_utils.py     # Graphs & plots
│   └── logging_utils.py           # Logging & audit
│
├── outputs/                       # Generated outputs
│   ├── reports/                   # JSON, TXT, PDF
│   ├── graphs/                    # Visualizations
│   └── transcripts/               # Transcription files
│
├── data/                          # Input audio files
│
├── config.py                      # Configuration
├── main.py                        # CLI entry point
├── demo.py                        # Demo script
├── requirements.txt               # Dependencies
├── setup.py                       # Package setup
├── README.md                      # Documentation
├── QUICKSTART.md                  # Quick start guide
├── ARCHITECTURE.md                # This file
└── LICENSE                        # MIT License
```

---

## Design Principles

### 1. **Modularity**
- Each R-module is self-contained
- Can run independently or as part of pipeline
- Clear input/output contracts

### 2. **Scalability**
- Easy to add new modules (R5, R6, etc.)
- Pluggable AI integrations
- Configurable processing parameters

### 3. **Explainability**
- Every decision is logged
- Confidence scores for all outputs
- AI reasoning traces
- Visual explanations

### 4. **Forensic Integrity**
- Complete audit trail
- Chain of custody tracking
- Immutable event logging
- Governance compliance

### 5. **Flexibility**
- CLI and Python API
- Multiple output formats
- Optional module execution
- Configurable thresholds

---

## Extension Points

### Adding New Modules

```python
# Create new module
class R5_NewModule:
    def __init__(self, logger=None):
        self.logger = logger
    
    def process(self, audio, sample_rate):
        # Your analysis logic
        return results
    
    def get_output(self):
        return {"module": "R5_NewModule", "status": "ready"}

# Register in AuralyticsCore
def run_new_module(self):
    from modules.r5_new_module import R5_NewModule
    r5 = R5_NewModule(logger=self.logger)
    result = r5.process(self.audio_data, self.sample_rate)
    self.module_outputs["r5_new_module"] = result
    return result
```

### Adding New AI Integrations

```python
# Create integration class
class NewAIService:
    def __init__(self, api_key, enabled=False):
        self.api_key = api_key
        self.enabled = enabled
    
    def analyze(self, data):
        if not self.enabled:
            return self._mock_response(data)
        # Real API call
        return response

# Add to config.py
NEW_AI_CONFIG = {
    "enabled": False,
    "api_key": "your_key",
    "endpoint": "https://api.example.com"
}

# Use in modules
from core.ai_integrations import NewAIService
ai_service = NewAIService(**NEW_AI_CONFIG)
result = ai_service.analyze(data)
```

---

## Performance Considerations

- **Audio Loading:** Lazy loading for large files
- **Parallel Processing:** Modules can run in parallel
- **Caching:** Preprocessed audio cached in memory
- **Streaming:** Future support for real-time analysis

---

## Security Considerations

- **Input Validation:** File type and size checks
- **Sanitization:** Path traversal prevention
- **API Keys:** Environment variable storage
- **Audit Logging:** All operations tracked
- **Data Privacy:** Local processing by default

---

**For implementation details, see individual module docstrings and README.md**

