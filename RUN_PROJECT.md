# Auralytics - Complete Execution Guide

This document provides a step-by-step guide to run the Auralytics forensic audio analysis system with both frontend and backend.

---

## 📋 Table of Contents
1. [API Keys Configuration](#api-keys-configuration)
2. [Installation](#installation)
3. [Running the Backend Server](#running-the-backend-server)
4. [Accessing the Frontend](#accessing-the-frontend)
5. [Testing the System](#testing-the-system)
6. [Troubleshooting](#troubleshooting)

---

## 🔑 API Keys Configuration

### Step 1: Set Environment Variables

**For macOS/Linux (Terminal):**
```bash
export IBM_GRANITE_URL="https://us-south.ml.watsonx.ibm.com"
export IBM_GRANITE_API_KEY="5m1uI-nO7Bq2wnch-WErEjg6Mv_KZQ7l2-4z0wz_DF7E"
export IBM_GRANITE_PROJECT_ID="auralytics-forensic-audio"

export IBM_GOV_URL="https://us-south.ml.watsonx.ibm.com/governance"
export IBM_GOV_API_KEY="PtQ8TP5SeRv5ST3LGnEhoM--vA9-FFK0Qrnrj6PUsNBh"
export IBM_GOV_PROJECT_ID="auralytics-forensic-audio"
```

**For Windows (PowerShell):**
```powershell
$env:IBM_GRANITE_URL="https://us-south.ml.watsonx.ibm.com"
$env:IBM_GRANITE_API_KEY="5m1uI-nO7Bq2wnch-WErEjg6Mv_KZQ7l2-4z0wz_DF7E"
$env:IBM_GRANITE_PROJECT_ID="auralytics-forensic-audio"

$env:IBM_GOV_URL="https://us-south.ml.watsonx.ibm.com/governance"
$env:IBM_GOV_API_KEY="PtQ8TP5SeRv5ST3LGnEhoM--vA9-FFK0Qrnrj6PUsNBh"
$env:IBM_GOV_PROJECT_ID="auralytics-forensic-audio"
```

**Alternative: Create .env file**
Create a `.env` file in the `auralytics/` directory:
```
IBM_GRANITE_URL=https://us-south.ml.watsonx.ibm.com
IBM_GRANITE_API_KEY=5m1uI-nO7Bq2wnch-WErEjg6Mv_KZQ7l2-4z0wz_DF7E
IBM_GRANITE_PROJECT_ID=auralytics-forensic-audio

IBM_GOV_URL=https://us-south.ml.watsonx.ibm.com/governance
IBM_GOV_API_KEY=PtQ8TP5SeRv5ST3LGnEhoM--vA9-FFK0Qrnrj6PUsNBh
IBM_GOV_PROJECT_ID=auralytics-forensic-audio
```

---

## 📦 Installation

### Step 1: Navigate to Project Directory
```bash
cd /Users/aditisagesh/Desktop/Auralytics/Auralytics-/auralytics
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

**Core dependencies will be installed:**
- Flask, Werkzeug (Web UI)
- numpy, librosa, soundfile (Audio processing)
- pandas, scikit-learn (Data & ML)
- matplotlib (Visualizations)
- reportlab (PDF reports)
- python-dotenv (Environment variables)

**Optional ML libraries:**
- lightgbm (Recommended for better detection)
- xgboost (Alternative ML model)

---

## 🖥️ Running the Backend Server

### Step 1: Start the Flask Server
```bash
python app.py
```

**Expected Output:**
```
================================================================================

  █████╗ ██╗   ██╗██████╗  █████╗ ██╗  ██╗   ██╗████████╗██╗ ██████╗███╗   ██╗
 ██╔══██╗██║   ██║██╔══██╗██╔══██╗██║  ╚██╗ ██╔╝╚══██╔══╝██║██╔════╝████╗  ██║
 ███████║██║   ██║██████╔╝███████║██║   ╚████╔╝    ██║   ██║██║     ██╔██╗ ██║
 ██╔══██║██║   ██║██╔══██╗██╔══██║██║    ╚██╔╝     ██║   ██║██║     ██║╚██╗██║
 ██║  ██║╚██████╔╝██║  ██║██║  ██║███████╗██║      ██║   ██║╚██████╗██║ ╚████║
 ╚═╝  ╚═╝ ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝      ╚═╝   ╚═╝ ╚═════╝╚═╝  ╚═══╝

 Modular AI Forensic Audio Analyst with ML-powered Detection
 Version: 2.0.0

================================================================================

 🌐 Web UI Starting...
 📍 Access at: http://localhost:5000

 IBM Services Status:
 ✅ IBM Speech-to-Text
 ✅ IBM Granite AI
 ✅ IBM Watsonx.governance

 * Running on http://127.0.0.1:5000
 * Debug mode: ON
```

### Step 2: Keep the Server Running
The Flask server must remain running in the terminal. Leave this terminal open.

---

## 🌐 Accessing the Frontend

### Step 1: Open Your Web Browser

Navigate to:
```
http://localhost:5000
```

### Step 2: You Should See the Auralytics Dashboard

The home page displays:
- System information (version 2.0.0)
- IBM services status
- Navigation options

---

## 🧪 Testing the System

### Test 1: Quick Health Check
Open in browser:
```
http://localhost:5000/test
```
You should see a test page confirming the server is working.

### Test 2: Run a Complete Analysis

1. **Click "Start New Analysis"** on the home page

2. **Upload Files:**
   - Evidence Audio: Select `data/demo_evidence.wav`
   - Reference Audio: Select `data/demo_reference.wav` (optional)

3. **Enter Case ID:** `TEST_001` (or leave blank for auto-generated)

4. **Click "Start Analysis"**

5. **Wait for completion** (progress bar will show 0-100%)

6. **View Results:**
   - Speaker verification results
   - Full transcription
   - Tampering detection verdict
   - Timeline graph

7. **Download Reports:**
   - JSON format
   - TXT format
   - PDF format (if reportlab installed)

---

## 📁 Project Structure

```
auralytics/
├── app.py                    # Flask web server (Backend)
├── config.py                 # System configuration
├── requirements.txt          # Python dependencies
├── main.py                   # CLI forensic analysis
├── train_model.py            # ML model training
├── demo.py                   # Layer 2 demo
├── demo_layer1.py            # Layer 1 demo
│
├── core/                     # Core modules
│   ├── auralytics_core.py    # Main orchestrator
│   ├── general_module.py     # G module
│   └── ai_integrations.py    # IBM AI integration
│
├── modules/                  # Analysis modules
│   ├── r1_speaker_verification.py  # R1: Speaker ID
│   ├── r2_transcription.py         # R2: Speech-to-text
│   ├── r3_tampering_detection.py   # R3: Deepfake detection
│   └── r4_report_generator.py      # R4: Report generation
│
├── layer1/                   # ML training (Layer 1)
│   ├── dataset_manager.py
│   ├── feature_extractor.py
│   ├── model_trainer.py
│   └── model_registry.py
│
├── static/                   # Frontend assets
│   ├── css/style.css
│   └── js/analyze.js
│
├── templates/                # HTML templates
│   ├── index.html
│   ├── analyze.html
│   ├── results.html
│   └── history.html
│
├── data/                     # Sample audio files
│   ├── demo_evidence.wav
│   ├── demo_reference.wav
│   └── demo_tampered.wav
│
├── outputs/                  # Generated outputs
│   ├── reports/              # JSON, TXT, PDF reports
│   ├── graphs/               # Timeline visualizations
│   └── transcripts/          # Transcription files
│
├── uploads/                  # Uploaded audio files
└── models/                   # Trained ML models
```

---

## 🛠️ Troubleshooting

### Problem: ModuleNotFoundError

**Error:**
```
ModuleNotFoundError: No module named 'librosa'
```

**Solution:**
```bash
pip install librosa soundfile scipy
```

### Problem: Analysis stuck at 20%

**Solution:**
- The system skips preprocessing to avoid delays
- Progress should jump to 30% and continue
- Check Flask console for log messages

### Problem: IBM Services showing ⚠️

**Solution:**
Verify environment variables are set:
```bash
echo $IBM_GRANITE_API_KEY
echo $IBM_GOV_API_KEY
```

If empty, re-run the export commands.

### Problem: Can't access localhost:5000

**Solution:**
1. Check if Flask server is running in terminal
2. Try http://127.0.0.1:5000 instead
3. Disable firewall temporarily for testing
4. Check if port 5000 is in use: `lsof -i :5000`

### Problem: Audio file not supported

**Solution:**
Convert to WAV format:
```bash
ffmpeg -i input.mp3 -ar 16000 -ac 1 output.wav
```

### Problem: PDF generation failed

**Solution:**
```bash
pip install reportlab
```

---

## ✅ Success Checklist

- [ ] API keys configured (environment variables set)
- [ ] Dependencies installed (`pip install -r requirements.txt`)
- [ ] Flask server running (`python app.py`)
- [ ] Frontend accessible at http://localhost:5000
- [ ] Test page loads (http://localhost:5000/test)
- [ ] Complete analysis runs successfully
- [ ] Reports generated in outputs/reports/
- [ ] Timeline graph created in outputs/graphs/

---

## 🎉 You're Ready!

**Auralytics is now running with:**
- ✅ Backend: Flask server on http://localhost:5000
- ✅ Frontend: Modern web interface
- ✅ IBM Granite AI: Explainable AI reasoning
- ✅ IBM Watsonx.governance: Audit & compliance tracking

**For questions or issues:**
- Check `EXECUTION_GUIDE.md` for detailed documentation
- Check `WEB_UI_TROUBLESHOOTING.md` for UI issues
- Review console logs for error messages

---

**Built for IBM HYPERNOVA 2025 Hackathon** 🏆

