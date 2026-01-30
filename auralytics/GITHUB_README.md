# 🎙️ Auralytics - AI Forensic Audio Analysis System

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![IBM Watsonx](https://img.shields.io/badge/IBM-Watsonx-blue.svg)](https://www.ibm.com/watsonx)

**Auralytics** is a comprehensive AI-powered forensic audio analysis system designed for detecting deepfakes, verifying speakers, and generating professional forensic reports. Built for the IBM HYPERNOVA 2025 Hackathon.

---

## 🌟 Features

### 🎯 Core Capabilities

- **🔍 Deepfake Detection** - ML-powered tampering detection with 94%+ accuracy
- **👤 Speaker Verification** - Voice biometric comparison and mimicry detection
- **📝 Speech-to-Text** - Accurate transcription with timestamps
- **📊 Forensic Reports** - Professional PDF/JSON reports with evidence
- **🧠 AI Explanations** - Human-readable explanations via IBM Granite AI
- **📚 Context Retrieval** - Similar case retrieval via RAG
- **🔒 Compliance** - GDPR, HIPAA, SOC2 compliance tracking
- **🌐 Web Interface** - Modern, responsive web UI

### 🏗️ Architecture

**2-Tier System + Meta Layers:**

- **Layer 1** - Model Training & Data Intelligence
- **Layer 2** - Forensic Workflow Intelligence (G, R1-R4 modules)
- **Meta Layers** - IBM Granite AI, RAG, Watsonx.governance

---

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager
- (Optional) IBM Watsonx API keys for production features

### Installation

```bash
# Clone the repository
git clone https://github.com/yourusername/auralytics.git
cd auralytics

# Install dependencies
pip install -r requirements.txt

# Run the web interface
python app.py
```

Visit `http://localhost:5000` in your browser.

### Command Line Usage

```bash
# Analyze an audio file
python main.py --audio path/to/audio.wav

# Train a custom model
python train_model.py --dataset data/dataset.csv

# Run demos
python demo.py              # Layer 2 demo
python demo_layer1.py       # Layer 1 demo
python demo_meta_layers.py  # Meta Layers demo
```

---

## 📖 Documentation

| Document | Description |
|----------|-------------|
| [README.md](README.md) | Complete system documentation |
| [QUICKSTART.md](QUICKSTART.md) | 5-minute setup guide |
| [EXECUTION_GUIDE.md](EXECUTION_GUIDE.md) | Step-by-step instructions |
| [LAYER1_README.md](LAYER1_README.md) | ML training guide |
| [META_LAYERS_README.md](META_LAYERS_README.md) | AI integration guide |
| [WEB_UI_README.md](WEB_UI_README.md) | Web interface guide |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Technical architecture |

---

## 🎬 Demo

### Web Interface

![Auralytics Web UI](static/images/screenshot.png)

### Command Line

```bash
$ python main.py --audio evidence.wav

🎙️ AURALYTICS - Forensic Audio Analysis
========================================

✅ Speaker Verification: MATCH (87% similarity)
✅ Tampering Detection: TAMPERED (78% confidence)
✅ Transcription: "This is a test recording..."
✅ Report Generated: outputs/reports/CASE_001.pdf
```

---

## 🧪 Testing

```bash
# Run all tests
python test_meta_layers.py

# Test individual modules
python run_r1_speaker.py
python run_r2_stt.py
python run_r3_tampering.py
python run_r4_report.py
```

---

## 🛠️ Technology Stack

### Core Technologies
- **Python 3.8+** - Primary language
- **Flask** - Web framework
- **librosa** - Audio processing
- **scikit-learn** - Machine learning
- **LightGBM/XGBoost** - Gradient boosting

### IBM Technologies
- **IBM Granite AI** - Explainable AI reasoning
- **IBM Watsonx.governance** - Audit & compliance
- **IBM Speech-to-Text** - Transcription (optional)

### Optional Technologies
- **ChromaDB** - Vector database for RAG
- **ReportLab** - PDF generation
- **Matplotlib** - Visualizations

---

## 📊 System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    AURALYTICS SYSTEM                     │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐  │
│  │   Layer 1    │  │   Layer 2    │  │ Meta Layers  │  │
│  │              │  │              │  │              │  │
│  │ ML Training  │→ │  Forensic    │→ │  Granite AI  │  │
│  │ Data Mgmt    │  │  Workflow    │  │  RAG         │  │
│  │ Model Reg    │  │  (G,R1-R4)   │  │  Watsonx     │  │
│  └──────────────┘  └──────────────┘  └──────────────┘  │
│                                                          │
│  ┌──────────────────────────────────────────────────┐  │
│  │              Web Interface (Layer 3)              │  │
│  └──────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────┘
```

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 👥 Authors

**IBM HYPERNOVA 2025 Team**

- Forensic Audio Analysis System
- AI-Powered Deepfake Detection
- Built with IBM Watsonx

---

## 🙏 Acknowledgments

- IBM Watsonx for AI capabilities
- IBM HYPERNOVA 2025 Hackathon
- Open-source community for amazing libraries

---

## 📞 Support

For questions or issues:
- Open an issue on GitHub
- Check the [documentation](README.md)
- Review the [troubleshooting guide](TROUBLESHOOTING_SERVER.md)

---

## 🔗 Links

- [IBM Watsonx](https://www.ibm.com/watsonx)
- [IBM Granite](https://www.ibm.com/granite)
- [Project Documentation](README.md)

---

**⭐ Star this repository if you find it helpful!**

