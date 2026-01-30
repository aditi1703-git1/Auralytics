# 🔌 IBM Integration Guide for Auralytics

This guide explains how to configure and use the IBM AI service integrations in Auralytics.

---

## 📋 Overview

Auralytics now integrates with **three IBM AI services**:

1. **IBM Speech-to-Text** - Advanced transcription for R2 module
2. **IBM Watsonx.ai (Granite)** - AI reasoning and explanations
3. **IBM Watsonx.governance** - Audit logging and compliance tracking

All services are **optional** and auto-enable when credentials are configured. The system gracefully falls back to mock/local implementations if services are unavailable.

---

## ⚙️ Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

Required packages:
- `python-dotenv>=1.0.0` - Environment variable management
- `requests>=2.28.0` - HTTP API calls

### 2. Configure IBM API Credentials

Create a `.env` file in the project root directory:

```bash
# IBM Speech-to-Text API
IBM_STT_API_KEY=your_speech_to_text_api_key_here
IBM_STT_URL=https://api.us-south.speech-to-text.watson.cloud.ibm.com

# IBM Watsonx.ai (Granite) API
IBM_GRANITE_API_KEY=your_granite_api_key_here
IBM_GRANITE_URL=https://us-south.ml.cloud.ibm.com
IBM_GRANITE_PROJECT_ID=your_project_uuid_here

# IBM Watsonx.governance API
IBM_GOV_API_KEY=your_governance_api_key_here
IBM_GOV_URL=https://us-south.ml.cloud.ibm.com
IBM_GOV_PROJECT_ID=auralytics-forensic-audio
```

**Important Notes:**
- Replace `your_*_api_key_here` with your actual IBM API keys
- Replace `your_project_uuid_here` with your IBM Cloud project UUID (must be a valid UUID v4)
- Update URLs to match your IBM Cloud region (e.g., `us-south`, `eu-gb`, `eu-de`, `jp-tok`)
- Keep the `.env` file secure and **never commit it to version control**

**How to get your IBM Cloud Project ID:**
1. Log into [IBM Cloud Console](https://cloud.ibm.com/)
2. Navigate to **Projects** or **Watsonx.ai**
3. Create a new project or select an existing one
4. Copy the Project ID (it will be a UUID like `12345678-1234-1234-1234-123456789abc`)

### 3. Verify Connectivity

Run the verification script to test all IBM services:

```bash
python verify_ibm_integrations.py
```

Expected output:
```
================================================================================
 AURALYTICS IBM SERVICE CONNECTIVITY CHECK 
================================================================================

✅ .env file found

Testing IBM service connections...
--------------------------------------------------------------------------------

✅ IBM Speech-to-Text: Connected
✅ IBM Granite (Watsonx.ai): Connected
✅ IBM Watsonx.governance: Connected

================================================================================
✅ All IBM services are active! You're ready to run Auralytics 🎧
================================================================================
```

---

## 🚀 Usage

### Running the Full Pipeline

The main pipeline automatically uses IBM services when configured:

```bash
python main.py --audio data/evidence.wav --reference data/reference.wav
```

The banner will show IBM service status:

```
🔌 IBM Service Status:
   ✅ IBM Speech-to-Text: ENABLED
   ✅ IBM Granite (Watsonx.ai): ENABLED
   ✅ IBM Watsonx.governance: ENABLED
```

### Running Individual Modules

Each module can run independently:

#### R1 - Speaker Verification
```bash
python run_r1_speaker.py data/evidence.wav data/reference.wav
```

#### R2 - Transcription (IBM Speech-to-Text)
```bash
python run_r2_stt.py data/evidence.wav
python run_r2_stt.py data/noisy_audio.wav --noisy
```

#### R3 - Tampering Detection
```bash
python run_r3_tampering.py data/suspicious_audio.wav
```

#### R4 - Report Generation
```bash
python run_r4_report.py --case-id CASE_2024_001
```

---

## 🔧 Technical Details

### IBM Speech-to-Text Integration

**Location:** `modules/r2_transcription.py`

**Features:**
- Automatic fallback chain: IBM STT → Google Speech Recognition → Mock
- Supports both clean and noisy audio modes
- Returns confidence scores and word-level timestamps
- Handles audio preprocessing (resampling, normalization)

**API Endpoint:**
```
POST {IBM_STT_URL}/v1/recognize
Authorization: Basic ("apikey", IBM_STT_API_KEY)
Content-Type: audio/wav
```

### IBM Watsonx.ai (Granite) Integration

**Location:** `core/ai_integrations.py` - `GraniteAI` class

**Features:**
- Generates AI explanations for forensic findings
- Auto-enables when credentials are available
- Configurable temperature and token limits
- Graceful fallback to mock explanations

**API Endpoint:**
```
POST {IBM_GRANITE_URL}/ml/v1/text/generation?version=2023-05-29
Authorization: Bearer {IBM_GRANITE_API_KEY}
Model: ibm/granite-13b-chat-v2
```

### IBM Watsonx.governance Integration

**Location:** `core/ai_integrations.py` - `WatsonxGovernance` class

**Features:**
- Tracks all forensic analysis events
- Maintains audit trail for compliance
- Stores events both locally and in IBM cloud
- Supports multiple compliance frameworks (GDPR, HIPAA, SOC2)

**API Endpoint:**
```
POST {IBM_GOV_URL}/ml/v1/governance/events
Authorization: Bearer {IBM_GOV_API_KEY}
X-Project-ID: {IBM_GOV_PROJECT_ID}
```

---

## 🛠️ Troubleshooting

### Service Not Connecting

1. **Check credentials:**
   ```bash
   python verify_ibm_integrations.py
   ```

2. **Verify .env file location:**
   - Must be in project root directory
   - Check file permissions (should be readable)

3. **Check network connectivity:**
   - Ensure firewall allows HTTPS connections
   - Verify IBM Cloud service URLs are correct for your region

4. **Check API key validity:**
   - Log into IBM Cloud console
   - Verify API keys are active and not expired
   - Ensure service instances are running

### Common Error Messages

**"Credentials not configured in .env file"**
- Solution: Create `.env` file with required credentials

**"Connection timeout"**
- Solution: Check network connectivity and firewall settings

**"HTTP 401: Unauthorized"**
- Solution: Verify API key is correct and not expired

**"HTTP 403: Forbidden"**
- Solution: Check service permissions in IBM Cloud console

---

## 📊 Service Status Monitoring

The system provides real-time service status:

1. **At startup:** Banner shows which services are enabled
2. **In logs:** Each module logs IBM service availability
3. **In reports:** Final reports indicate which IBM services were used

Example log output:
```
[R2_Transcription] IBM Speech-to-Text: ENABLED
[GraniteAI] Initialized with IBM Watsonx.ai
[WatsonxGovernance] Initialized for project: auralytics-forensic-audio
```

---

## 🔒 Security Best Practices

1. **Never commit `.env` file to version control**
   - Add `.env` to `.gitignore`
   - Use environment variables in production

2. **Rotate API keys regularly**
   - Update keys in IBM Cloud console
   - Update `.env` file with new keys

3. **Use least-privilege access**
   - Grant only necessary permissions to API keys
   - Use separate keys for dev/staging/production

4. **Monitor API usage**
   - Check IBM Cloud usage dashboard
   - Set up billing alerts

---

## 📚 Additional Resources

- [IBM Speech-to-Text Documentation](https://cloud.ibm.com/docs/speech-to-text)
- [IBM Watsonx.ai Documentation](https://www.ibm.com/docs/en/watsonx-as-a-service)
- [IBM Watsonx.governance Documentation](https://www.ibm.com/docs/en/watsonx/governance)

---

## ✅ Quick Checklist

- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Create `.env` file with IBM credentials
- [ ] Run verification: `python verify_ibm_integrations.py`
- [ ] Test individual modules: `python run_r2_stt.py <audio_file>`
- [ ] Run full pipeline: `python main.py --audio <file>`

---

**Need Help?** Check the troubleshooting section or run `python verify_ibm_integrations.py` for diagnostics.

