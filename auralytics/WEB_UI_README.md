# 🌐 Auralytics Web UI

## Overview

The Auralytics Web UI provides a modern, user-friendly interface for forensic audio analysis. Built with Flask and Bootstrap 5, it offers a professional web-based alternative to the command-line interface.

---

## ✨ Features

### 🎯 **Core Functionality**

- **Drag-and-Drop File Upload** - Easy audio file upload with validation
- **Real-Time Progress Tracking** - Live updates during analysis
- **Interactive Results Dashboard** - Visual presentation of analysis results
- **Multi-Format Report Downloads** - JSON, TXT, and PDF reports
- **Analysis History** - Track all previous analyses
- **IBM Service Status** - Real-time IBM AI service monitoring

### 📊 **Analysis Modules**

1. **Speaker Verification (R1)**
   - Voice biometric comparison
   - AI synthesis detection
   - Similarity scoring with visual progress bars

2. **Transcription (R2)**
   - IBM Watson Speech-to-Text integration
   - Confidence scoring
   - Disfluency detection

3. **Tampering Detection (R3)**
   - ML-powered manipulation detection
   - Timeline visualization
   - Segment-by-segment analysis

4. **Report Generation (R4)**
   - IBM Granite AI-powered explanations
   - Multiple output formats
   - Comprehensive forensic reports

---

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Install Flask and web dependencies
pip install Flask>=3.0.0 Werkzeug>=3.0.0

# Or install all requirements
pip install -r requirements.txt
```

### 2. Configure IBM Services

Make sure your `.env` file is configured with IBM API credentials:

```bash
# IBM Speech to Text
IBM_STT_API_KEY=your_api_key_here
IBM_STT_URL=your_service_url_here

# IBM Watsonx.ai (Granite)
IBM_GRANITE_API_KEY=your_api_key_here
IBM_GRANITE_URL=https://eu-de.ml.cloud.ibm.com
IBM_GRANITE_PROJECT_ID=your_project_id_here

# IBM Watsonx.governance
IBM_GOV_API_KEY=your_api_key_here
IBM_GOV_URL=https://eu-de.ml.cloud.ibm.com
IBM_GOV_PROJECT_ID=your_project_id_here
```

### 3. Start the Web Server

```bash
python app.py
```

### 4. Access the Web UI

Open your browser and navigate to:

```
http://localhost:5000
```

---

## 📁 Project Structure

```
auralytics/
├── app.py                      # Flask application
├── templates/                  # HTML templates
│   ├── base.html              # Base template
│   ├── index.html             # Home page
│   ├── analyze.html           # Analysis page
│   ├── results.html           # Results page
│   └── history.html           # History page
├── static/                     # Static assets
│   ├── css/
│   │   └── style.css          # Custom styles
│   └── js/
│       ├── main.js            # Main JavaScript
│       ├── analyze.js         # Analysis page logic
│       └── results.js         # Results page logic
└── uploads/                    # Uploaded audio files (auto-created)
```

---

## 🎨 User Interface

### **Home Page**

- System overview and IBM service status
- Quick access to analysis and history
- Feature highlights and module descriptions

### **Analysis Page**

- **Case Information** - Optional case ID input
- **File Upload** - Evidence and reference audio files
- **Analysis Options** - Enable/disable specific modules
- **Progress Tracking** - Real-time analysis progress
- **IBM Service Indicators** - Service availability status

### **Results Page**

- **Case Summary** - Case ID, status, completion time
- **Speaker Verification** - Verdict, similarity score, confidence
- **Transcription** - Full transcript with word count
- **Tampering Detection** - Verdict, timeline visualization
- **Report Downloads** - JSON, TXT, PDF formats

### **History Page**

- **Analysis List** - All previous analyses
- **Status Tracking** - Completed, running, failed
- **Quick Access** - View results directly from history

---

## 🔧 API Endpoints

### **System Status**

```
GET /api/status
```

Returns system information and IBM service status.

### **File Upload**

```
POST /api/upload
```

Upload evidence and reference audio files.

**Form Data:**
- `evidence` (required) - Evidence audio file
- `reference` (optional) - Reference audio file

### **Start Analysis**

```
POST /api/analyze
```

Start a new forensic analysis.

**JSON Body:**
```json
{
  "evidence_path": "path/to/evidence.wav",
  "reference_path": "path/to/reference.wav",
  "case_id": "CASE_001",
  "skip_speaker_verification": false,
  "skip_transcription": false,
  "skip_tampering": false,
  "noisy": false
}
```

### **Job Status**

```
GET /api/job/<job_id>
```

Get the status of an analysis job.

### **Get Results**

```
GET /api/results/<job_id>
```

Get the complete results of a completed analysis.

### **Download Report**

```
GET /api/report/<case_id>/<format>
```

Download a report in the specified format (json, txt, pdf).

### **Get Timeline Graph**

```
GET /api/graph/<case_id>
```

Get the tampering detection timeline visualization.

---

## 🎯 Usage Examples

### **Basic Analysis**

1. Navigate to **New Analysis** page
2. Upload evidence audio file
3. (Optional) Upload reference audio for speaker verification
4. Select analysis modules to run
5. Click **Start Analysis**
6. Monitor real-time progress
7. View results when complete
8. Download reports as needed

### **Speaker Verification Only**

1. Upload both evidence and reference audio
2. Uncheck "Transcription" and "Tampering Detection"
3. Keep "Speaker Verification" checked
4. Start analysis

### **Noisy Audio Processing**

1. Upload audio file
2. Check "Noisy Audio Mode" option
3. Start analysis with enhanced processing

---

## 🔒 Security Considerations

### **File Upload Security**

- Maximum file size: 100MB
- Allowed formats: WAV, MP3, FLAC, OGG, M4A, AAC
- Secure filename handling with `werkzeug.secure_filename`
- Files stored in isolated `uploads/` directory

### **Session Management**

- Secure session keys using `secrets.token_hex()`
- Session-based job tracking

### **API Security**

- Input validation on all endpoints
- Error handling to prevent information leakage
- File path sanitization

---

## 🎨 Customization

### **Styling**

Edit `static/css/style.css` to customize:
- Colors and themes
- Layout and spacing
- Component styles
- Animations

### **Branding**

Update in `templates/base.html`:
- Logo and brand name
- Navigation menu
- Footer content

### **Features**

Modify `app.py` to:
- Add new API endpoints
- Customize analysis options
- Integrate additional services

---

## 🐛 Troubleshooting

### **Port Already in Use**

If port 5000 is already in use, change it in `app.py`:

```python
app.run(debug=True, host='0.0.0.0', port=8080)
```

### **File Upload Fails**

- Check file size (max 100MB)
- Verify file format is supported
- Ensure `uploads/` directory exists and is writable

### **IBM Services Not Working**

- Verify `.env` file exists in project root
- Check API keys are valid
- Run `python verify_ibm_integrations.py` to test connectivity

### **Analysis Stuck**

- Check console/terminal for error messages
- Verify audio files are valid
- Check system resources (CPU, memory)

---

## 📊 Performance

### **Recommended Specifications**

- **CPU:** 4+ cores
- **RAM:** 8GB+ 
- **Storage:** 10GB+ free space
- **Network:** Stable internet for IBM API calls

### **Optimization Tips**

- Use WAV format for faster processing
- Enable only needed analysis modules
- Process shorter audio clips for faster results
- Use production WSGI server (Gunicorn, uWSGI) for deployment

---

## 🚀 Production Deployment

### **Using Gunicorn (Linux/Mac)**

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 app:app
```

### **Using Waitress (Windows)**

```bash
pip install waitress
waitress-serve --host=0.0.0.0 --port=5000 app:app
```

### **Environment Variables**

Set `FLASK_ENV=production` for production deployment:

```bash
export FLASK_ENV=production  # Linux/Mac
set FLASK_ENV=production     # Windows
```

---

## 📝 License

MIT License - See main project LICENSE file

---

## 🤝 Support

For issues or questions:

1. Check this README
2. Review `IBM_INTEGRATION_README.md` for IBM service setup
3. Run `python verify_ibm_integrations.py` to test services
4. Check Flask logs in console/terminal

---

## 🎉 Features Roadmap

### **Planned Enhancements**

- [ ] Batch processing multiple files
- [ ] Real-time audio recording
- [ ] Advanced filtering and search in history
- [ ] User authentication and multi-user support
- [ ] Export analysis comparison reports
- [ ] WebSocket for real-time progress updates
- [ ] Dark mode theme
- [ ] Mobile-responsive improvements

---

**Built with ❤️ for the IBM Hackathon**

🎧 **Happy Analyzing!**

