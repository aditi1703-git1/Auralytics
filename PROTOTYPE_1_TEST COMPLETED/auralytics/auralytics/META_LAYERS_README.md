# 🧠 META LAYERS - AI Integration Guide

## Overview

The Meta Layers provide cross-functional AI capabilities that enhance the forensic analysis workflow with explainability, context retrieval, and governance.

### Components

1. **IBM Granite AI** - Explainable AI reasoning and risk assessment
2. **RAG (Retrieval-Augmented Generation)** - Contextual information retrieval
3. **Watsonx.governance** - Audit trail, compliance, and model governance

---

## 🎯 IBM Granite AI

### Purpose

Granite AI provides explainable reasoning for forensic analysis results, generating human-readable explanations and risk assessments.

### Features

- **Explanation Generation**: Convert technical analysis results into clear forensic reports
- **Risk Assessment**: Automated risk scoring and level determination
- **Chain-of-Thought Reasoning**: Step-by-step explanation of conclusions
- **Multi-language Support**: Generate explanations in multiple languages
- **Caching**: Automatic caching of repeated queries for performance

### Usage

#### Basic Usage

```python
from core.ai_integrations import GraniteAI

# Initialize (mock mode)
granite = GraniteAI(enabled=False)

# With API (production mode)
granite = GraniteAI(
    api_endpoint="https://api.watsonx.ai/v1",
    api_key="your-api-key",
    model="granite-forensic-reasoning-v1",
    enabled=True
)

# Generate explanation
analysis_results = {
    "speaker_verification": {"match": True, "similarity_score": 0.87},
    "tampering_detection": {"verdict": "TAMPERED", "confidence": 0.78}
}

explanation = granite.generate_explanation(
    analysis_results,
    context="Evidence from Case #2025-001",
    language="en"
)

print(explanation)
```

#### Risk Assessment

```python
# Generate risk assessment
risk = granite.generate_risk_assessment(analysis_results)

print(f"Risk Score: {risk['risk_score']}")
print(f"Risk Level: {risk['risk_level']}")  # LOW, MEDIUM, HIGH
print(f"Risk Factors: {risk['risk_factors']}")
print(f"Recommendations: {risk['recommendations']}")
```

### Configuration

In `config.py`:

```python
GRANITE_CONFIG = {
    "enabled": False,  # Set to True for production
    "api_endpoint": "https://api.watsonx.ai/v1",
    "api_key": "",  # Set your API key
    "model": "granite-forensic-reasoning-v1",
    "temperature": 0.3,
    "max_tokens": 1500
}
```

---

## 📚 RAG Retriever

### Purpose

RAG provides contextual information retrieval from a vector database, enabling the system to access historical cases, speaker profiles, and forensic knowledge.

### Features

- **Speaker Profile Retrieval**: Access stored voice profiles and characteristics
- **Similar Case Retrieval**: Find similar forensic cases for context
- **Voice Embedding Storage**: Store and search voice embeddings
- **Semantic Search**: Natural language queries for forensic knowledge
- **Multi-Database Support**: ChromaDB, Pinecone, Weaviate

### Usage

#### Basic Usage

```python
from core.ai_integrations import RAGRetriever

# Initialize with ChromaDB (local)
rag = RAGRetriever(
    vector_db="chroma",
    collection_name="forensic_cases",
    enabled=True,
    db_path="vector_db"
)

# Retrieve speaker profile
profile = rag.retrieve_speaker_profile("SPEAKER_001")
print(profile)

# Find similar cases
similar_cases = rag.retrieve_similar_cases(
    query="audio tampering with voice synthesis",
    top_k=5
)

for case in similar_cases:
    print(f"{case['case_id']}: {case['similarity_score']:.2%}")
```

#### Storing Data

```python
# Store speaker profile
profile_data = {
    "name": "John Doe",
    "voice_characteristics": {
        "pitch_range": "120-180 Hz",
        "accent": "American English"
    }
}

rag.store_speaker_profile(
    speaker_id="SPEAKER_001",
    profile=profile_data,
    embedding=voice_embedding  # Optional
)

# Store forensic case
case_data = {
    "case_id": "CASE_2025_001",
    "description": "Audio tampering investigation",
    "verdict": "TAMPERED",
    "date": "2025-01-15"
}

rag.store_case(
    case_id="CASE_2025_001",
    case_data=case_data,
    embedding=case_embedding  # Optional
)
```

#### Database Statistics

```python
stats = rag.get_statistics()
print(f"Documents: {stats['document_count']}")
print(f"Database: {stats['vector_db']}")
```

### Supported Vector Databases

#### ChromaDB (Recommended for Local)

```bash
pip install chromadb
```

```python
rag = RAGRetriever(
    vector_db="chroma",
    db_path="vector_db",
    enabled=True
)
```

#### Pinecone (Cloud)

```bash
pip install pinecone-client
```

```python
rag = RAGRetriever(
    vector_db="pinecone",
    enabled=True
)
```

#### Weaviate (Hybrid)

```bash
pip install weaviate-client
```

```python
rag = RAGRetriever(
    vector_db="weaviate",
    enabled=True
)
```

### Configuration

In `config.py`:

```python
RAG_CONFIG = {
    "enabled": False,  # Set to True for production
    "vector_db": "chroma",  # chroma, pinecone, weaviate
    "collection_name": "forensic_voice_profiles",
    "db_path": "vector_db",
    "embedding_model": "sentence-transformers/all-MiniLM-L6-v2"
}
```

---

## 🔒 Watsonx.governance

### Purpose

Watsonx.governance provides comprehensive audit trail, compliance tracking, and model governance for forensic operations.

### Features

- **Complete Audit Trail**: Track all forensic operations
- **Compliance Reporting**: GDPR, HIPAA, SOC2 compliance
- **Model Governance**: Track model versions and performance
- **Chain of Custody**: Document evidence handling
- **Risk Monitoring**: Track and alert on high-risk events
- **Data Lineage**: Track data flow through the system
- **Local & Cloud Storage**: Dual audit log storage

### Usage

#### Basic Usage

```python
from core.ai_integrations import WatsonxGovernance

# Initialize
watsonx = WatsonxGovernance(
    project_id="auralytics-forensic",
    enabled=True,
    audit_log_path="audit_logs"
)

# Track events
watsonx.track_event(
    event_type="analysis_started",
    metadata={"case_id": "CASE_001", "audio_file": "evidence.wav"},
    severity="INFO",
    user_id="analyst_001"
)

watsonx.track_event(
    event_type="tampering_detected",
    metadata={"confidence": 0.87, "segments": 3},
    severity="WARNING",
    user_id="system"
)
```

#### Audit Trail

```python
# Get all events
all_events = watsonx.get_audit_trail()

# Filter by event type
tampering_events = watsonx.get_audit_trail(event_type="tampering_detected")

# Filter by severity
critical_events = watsonx.get_audit_trail(severity="CRITICAL")
```

#### Compliance Reporting

```python
# Generate general compliance report
report = watsonx.generate_compliance_report(framework="GENERAL")

# Generate GDPR compliance report
gdpr_report = watsonx.generate_compliance_report(framework="GDPR")

# Generate HIPAA compliance report
hipaa_report = watsonx.generate_compliance_report(framework="HIPAA")

print(f"Compliance Status: {report['compliance_status']}")
print(f"Total Events: {report['total_events']}")
print(f"Recommendations: {report['recommendations']}")
```

#### Export Audit Trail

```python
# Export as JSON
watsonx.export_audit_trail("audit_trail.json", format="json")

# Export as CSV
watsonx.export_audit_trail("audit_trail.csv", format="csv")
```

#### Session Management

```python
# Get session summary
summary = watsonx.get_session_summary()
print(f"Session ID: {summary['session_id']}")
print(f"Duration: {summary['session_duration']}")
print(f"Total Events: {summary['total_events']}")
```

### Event Types

Common event types to track:

- `analysis_started` - Forensic analysis initiated
- `analysis_completed` - Analysis finished
- `model_inference` - ML model prediction
- `tampering_detected` - Tampering found
- `speaker_verified` - Speaker verification performed
- `data_access` - Database or file access
- `report_generated` - Report created
- `workflow_started` - Workflow initiated
- `workflow_completed` - Workflow finished

### Severity Levels

- `INFO` - Normal operations
- `WARNING` - Potential issues
- `ERROR` - Errors occurred
- `CRITICAL` - Critical failures

### Configuration

In `config.py`:

```python
WATSONX_CONFIG = {
    "enabled": False,  # Set to True for production
    "api_endpoint": "https://api.watsonx.ai/governance",
    "api_key": "",  # Set your API key
    "project_id": "auralytics-forensic-audio",
    "audit_log_path": "audit_logs"
}
```

---

## 🔄 Integrated Workflow

### Complete Example

```python
from core.ai_integrations import GraniteAI, RAGRetriever, WatsonxGovernance

# Initialize all meta layers
granite = GraniteAI(enabled=True)
rag = RAGRetriever(enabled=True)
watsonx = WatsonxGovernance(enabled=True)

# Step 1: Start workflow
watsonx.track_event("workflow_started", {"case_id": "CASE_001"})

# Step 2: Retrieve context
similar_cases = rag.retrieve_similar_cases("deepfake detection", top_k=3)
watsonx.track_event("rag_retrieval", {"cases_found": len(similar_cases)})

# Step 3: Perform analysis (your analysis code here)
analysis_results = perform_forensic_analysis()
watsonx.track_event("analysis_completed", {"verdict": analysis_results['verdict']})

# Step 4: Generate explanation
explanation = granite.generate_explanation(analysis_results)
watsonx.track_event("explanation_generated", {"method": "granite_ai"})

# Step 5: Risk assessment
risk = granite.generate_risk_assessment(analysis_results)
watsonx.track_event("risk_assessment", {"risk_level": risk['risk_level']})

# Step 6: Generate compliance report
compliance = watsonx.generate_compliance_report()

# Step 7: Export audit trail
watsonx.export_audit_trail("outputs/audit_trail.json")
```

---

## 📦 Installation

### Required Packages

```bash
pip install requests
```

### Optional Packages

```bash
# For RAG with ChromaDB
pip install chromadb

# For RAG with Pinecone
pip install pinecone-client

# For RAG with Weaviate
pip install weaviate-client

# For embeddings
pip install sentence-transformers
```

---

## 🚀 Quick Start

```bash
# Run meta layers demo
python demo_meta_layers.py
```

---

## 📊 Benefits

### Explainability
- Clear, human-readable explanations of AI decisions
- Chain-of-thought reasoning for complex cases
- Risk assessment with actionable recommendations

### Context
- Access to historical cases and patterns
- Speaker profile database for verification
- Semantic search for forensic knowledge

### Governance
- Complete audit trail for legal compliance
- Automated compliance reporting
- Model versioning and performance tracking
- Chain of custody documentation

---

## 🎯 Production Deployment

### 1. Enable Meta Layers

Update `config.py`:

```python
GRANITE_CONFIG["enabled"] = True
RAG_CONFIG["enabled"] = True
WATSONX_CONFIG["enabled"] = True
```

### 2. Configure API Keys

```python
GRANITE_CONFIG["api_key"] = "your-granite-api-key"
WATSONX_CONFIG["api_key"] = "your-watsonx-api-key"
```

### 3. Initialize Vector Database

```bash
# For ChromaDB (local)
mkdir vector_db
```

### 4. Test Integration

```bash
python demo_meta_layers.py
```

---

## 📚 Additional Resources

- **IBM Granite Documentation**: https://www.ibm.com/granite
- **IBM Watsonx.governance**: https://www.ibm.com/watsonx/governance
- **ChromaDB Documentation**: https://docs.trychroma.com/
- **Pinecone Documentation**: https://docs.pinecone.io/
- **Weaviate Documentation**: https://weaviate.io/developers/weaviate

---

**Meta Layers Status:** ✅ Enhanced and Production-Ready

