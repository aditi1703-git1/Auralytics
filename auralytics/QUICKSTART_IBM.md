# 🚀 Quick Start: Auralytics with IBM Integration

Get up and running with Auralytics + IBM AI services in 5 minutes!

---

## ⚡ 3-Step Setup

### Step 1: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 2: Configure IBM Credentials

Create a `.env` file in the project root:

```bash
# Copy this template and fill in your IBM API keys
IBM_STT_API_KEY=your_speech_to_text_api_key
IBM_STT_URL=https://api.us-south.speech-to-text.watson.cloud.ibm.com

IBM_GRANITE_API_KEY=your_granite_api_key
IBM_GRANITE_URL=https://us-south.ml.cloud.ibm.com

IBM_GOV_API_KEY=your_governance_api_key
IBM_GOV_URL=https://us-south.ml.cloud.ibm.com
IBM_GOV_PROJECT_ID=auralytics-forensic-audio
```

### Step 3: Verify Connection

```bash
python verify_ibm_integrations.py
```

✅ If all services show "Connected", you're ready!

---

## 🎯 Usage Examples

### Example 1: Full Forensic Analysis

```bash
python main.py --audio data/evidence.wav --reference data/reference.wav
```

This runs the complete pipeline:
- ✅ Audio ingestion and preprocessing
- ✅ Speaker verification (R1)
- ✅ Transcription with IBM Speech-to-Text (R2)
- ✅ Tampering detection (R3)
- ✅ Forensic report generation (R4)

### Example 2: Transcription Only

```bash
python run_r2_stt.py data/interview.wav
```

For noisy audio:
```bash
python run_r2_stt.py data/noisy_recording.wav --noisy
```

### Example 3: Speaker Verification Only

```bash
python run_r1_speaker.py data/suspect_voice.wav data/known_voice.wav
```

### Example 4: Tampering Detection Only

```bash
python run_r3_tampering.py data/suspicious_audio.wav
```

---

## 📊 What You Get

### Console Output
Real-time progress with IBM service status:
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

🔌 IBM Service Status:
   ✅ IBM Speech-to-Text: ENABLED
   ✅ IBM Granite (Watsonx.ai): ENABLED
   ✅ IBM Watsonx.governance: ENABLED
```

### Generated Reports

After analysis, you'll find:

```
outputs/reports/
├── CASE_20240115_143022_report.json    # Structured JSON data
├── CASE_20240115_143022_report.txt     # Human-readable text
└── CASE_20240115_143022_report.pdf     # Professional PDF report
```

### Visualizations

```
outputs/graphs/
├── speaker_comparison_*.png            # Voice feature comparison
├── tampering_timeline_*.png            # Tampering detection timeline
└── waveform_*.png                      # Audio waveforms
```

---

## 🔍 Understanding the Output

### Speaker Verification Results
```
Verdict: MATCH
Similarity Score: 87%
Confidence: 92%
Mimicry Detected: False
AI Clone Detected: False
```

### Transcription Results
```
Method: ibm_speech_to_text
Confidence: 85%
Word Count: 234
Disfluencies: 5

Transcript:
"This is the transcribed content of the audio evidence..."
```

### Tampering Detection Results
```
Verdict: CLEAN
Overall Confidence: 91%
Tampered Percentage: 5.2%
Detection Method: ml_model
```

---

## 🛠️ Troubleshooting

### Problem: Services not connecting

**Solution:**
```bash
python verify_ibm_integrations.py
```

Check the output for specific error messages.

### Problem: "Credentials not configured"

**Solution:**
1. Ensure `.env` file exists in project root
2. Check that API keys are filled in (not placeholder text)
3. Verify no extra spaces or quotes around values

### Problem: "Connection timeout"

**Solution:**
1. Check internet connection
2. Verify firewall allows HTTPS connections
3. Confirm IBM service URLs match your region

---

## 💡 Pro Tips

### Tip 1: Run modules independently
Test each module separately before running the full pipeline:
```bash
python run_r2_stt.py test_audio.wav
```

### Tip 2: Use interactive mode
Run without arguments for guided setup:
```bash
python main.py
```

### Tip 3: Skip modules you don't need
```bash
python main.py --audio evidence.wav --skip-speaker-verification --skip-tampering
```

### Tip 4: Check logs for details
```bash
cat outputs/CASE_*.log
```

---

## 📁 Project Structure

```
auralytics/
├── .env                          # IBM API credentials (create this!)
├── main.py                       # Full pipeline entry point
├── verify_ibm_integrations.py   # Service connectivity test
├── run_r1_speaker.py            # Speaker verification standalone
├── run_r2_stt.py                # Transcription standalone
├── run_r3_tampering.py          # Tampering detection standalone
├── run_r4_report.py             # Report generation standalone
├── modules/                      # Core analysis modules
│   ├── r1_speaker_verification.py
│   ├── r2_transcription.py      # IBM STT integration here
│   ├── r3_tampering_detection.py
│   └── r4_report_generator.py
├── core/
│   ├── ai_integrations.py       # IBM Granite & Governance here
│   └── auralytics_core.py
└── outputs/                      # Generated reports and graphs
    ├── reports/
    └── graphs/
```

---

## 🎓 Next Steps

1. **Read the full documentation:** `IBM_INTEGRATION_README.md`
2. **Try the demo:** Use sample audio files in `data/` directory
3. **Customize settings:** Edit `config.py` for advanced options
4. **Explore Layer 1:** Train custom ML models with `layer1/`

---

## 📞 Getting Help

- **Verification script:** `python verify_ibm_integrations.py`
- **Full documentation:** See `IBM_INTEGRATION_README.md`
- **IBM Cloud Console:** Check service status and API keys

---

**Ready to analyze audio evidence? Start with:**
```bash
python verify_ibm_integrations.py && python main.py
```

🎧 Happy analyzing!

