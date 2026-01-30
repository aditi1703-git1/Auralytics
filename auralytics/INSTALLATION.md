# Installation Guide

Complete installation instructions for Auralytics on different platforms.

## 📋 System Requirements

### Minimum Requirements
- **OS:** Windows 10/11, macOS 10.14+, or Linux (Ubuntu 18.04+)
- **Python:** 3.8 or higher
- **RAM:** 4 GB minimum (8 GB recommended)
- **Storage:** 2 GB free space
- **Internet:** Required for initial setup and API features

### Recommended Requirements
- **Python:** 3.10 or higher
- **RAM:** 8 GB or more
- **Storage:** 5 GB free space
- **GPU:** Optional, for faster ML training

---

## 🚀 Installation Methods

### Method 1: Quick Install (Recommended)

```bash
# Clone the repository
git clone https://github.com/yourusername/auralytics.git
cd auralytics

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Visit `http://localhost:5000` in your browser.

### Method 2: Virtual Environment (Recommended for Development)

#### Windows

```powershell
# Clone the repository
git clone https://github.com/yourusername/auralytics.git
cd auralytics

# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

#### macOS/Linux

```bash
# Clone the repository
git clone https://github.com/yourusername/auralytics.git
cd auralytics

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

### Method 3: Development Install

```bash
# Clone the repository
git clone https://github.com/yourusername/auralytics.git
cd auralytics

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install in development mode
pip install -e .

# Install development dependencies
pip install pytest black flake8

# Run tests
python test_meta_layers.py
```

---

## 🔧 Configuration

### 1. Basic Configuration

The system works out-of-the-box with default settings. No configuration required for basic usage.

### 2. IBM API Configuration (Optional)

For production features (Granite AI, Speech-to-Text, Watsonx.governance):

1. **Get IBM API Keys:**
   - Visit [IBM Cloud](https://cloud.ibm.com/)
   - Create a Watsonx account
   - Generate API keys

2. **Configure API Keys:**

Edit `config.py`:

```python
# IBM Granite AI
GRANITE_CONFIG = {
    "enabled": True,
    "api_endpoint": "https://api.watsonx.ai/v1",
    "api_key": "your-granite-api-key",
    # ... other settings
}

# IBM Watsonx.governance
WATSONX_CONFIG = {
    "enabled": True,
    "api_endpoint": "https://api.watsonx.ai/governance",
    "api_key": "your-watsonx-api-key",
    # ... other settings
}
```

### 3. Optional Dependencies

For enhanced features:

```bash
# Vector database (RAG)
pip install chromadb

# Embeddings
pip install sentence-transformers

# Advanced audio processing
pip install noisereduce pydub

# Development tools
pip install pytest black flake8
```

---

## ✅ Verification

### Test Installation

```bash
# Test Meta Layers
python test_meta_layers.py

# Test individual modules
python run_r1_speaker.py
python run_r2_stt.py
python run_r3_tampering.py
python run_r4_report.py

# Run demo
python demo.py
```

### Expected Output

```
🎉 ALL META LAYERS TESTS PASSED! 🎉
TOTAL: 4/4 tests passed
```

---

## 🐛 Troubleshooting

### Common Issues

#### Issue: `ModuleNotFoundError: No module named 'librosa'`

**Solution:**
```bash
pip install librosa soundfile
```

#### Issue: `ImportError: cannot import name 'AuralyticsLogger'`

**Solution:**
```bash
# Ensure you're in the correct directory
cd auralytics
python app.py
```

#### Issue: Web server won't start

**Solution:**
```bash
# Check if port 5000 is in use
# Windows:
netstat -ano | findstr :5000

# macOS/Linux:
lsof -i :5000

# Use a different port
python app.py --port 8080
```

#### Issue: API keys not working

**Solution:**
1. Verify API keys are correct
2. Check API endpoint URLs
3. Ensure `enabled=True` in config
4. Check internet connection

### Platform-Specific Issues

#### Windows

- **Issue:** `error: Microsoft Visual C++ 14.0 is required`
  - **Solution:** Install [Visual C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/)

#### macOS

- **Issue:** `xcrun: error: invalid active developer path`
  - **Solution:** `xcode-select --install`

#### Linux

- **Issue:** `PortAudio library not found`
  - **Solution:** `sudo apt-get install portaudio19-dev`

---

## 📚 Next Steps

After installation:

1. **Read the Quick Start:** [QUICKSTART.md](QUICKSTART.md)
2. **Try the Web Interface:** `python app.py`
3. **Run Demos:** `python demo.py`
4. **Read Documentation:** [README.md](README.md)
5. **Configure IBM APIs:** (Optional) For production features

---

## 🆘 Getting Help

If you encounter issues:

1. Check [TROUBLESHOOTING_SERVER.md](TROUBLESHOOTING_SERVER.md)
2. Review [GitHub Issues](https://github.com/yourusername/auralytics/issues)
3. Open a new issue with:
   - Your OS and Python version
   - Complete error message
   - Steps to reproduce

---

## 🔄 Updating

To update to the latest version:

```bash
# Pull latest changes
git pull origin main

# Update dependencies
pip install -r requirements.txt --upgrade

# Restart the application
python app.py
```

---

**Installation complete! Ready to analyze audio! 🎙️**

