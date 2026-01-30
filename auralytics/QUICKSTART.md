# 🚀 Auralytics Quick Start Guide

Get up and running with Auralytics in 5 minutes!

---

## Step 1: Install Dependencies

```bash
cd auralytics
pip install -r requirements.txt
```

**Minimum required packages:**
```bash
pip install numpy librosa soundfile scipy matplotlib
```

---

## Step 2: Run the Demo

The easiest way to see Auralytics in action:

```bash
python demo.py
```

This will:
- ✅ Generate synthetic demo audio files
- ✅ Run complete forensic analysis
- ✅ Create reports and visualizations
- ✅ Show you where outputs are saved

---

## Step 3: Analyze Your Own Audio

### Interactive Mode (Easiest)

```bash
python main.py
```

Then follow the prompts to enter your audio file paths.

### Command Line Mode

```bash
# Basic analysis
python main.py --audio your_evidence.wav

# With reference audio for speaker verification
python main.py --audio evidence.wav --reference reference.wav

# Specify case ID
python main.py --audio evidence.wav --case-id CASE_2024_001

# Generate only PDF report
python main.py --audio evidence.wav --output-format pdf

# Use noisy environment mode for transcription
python main.py --audio noisy_audio.wav --noisy
```

---

## Step 4: Check Your Results

After analysis, check these directories:

```
outputs/
├── reports/           # Your forensic reports
│   ├── CASE_XXX_report.json
│   ├── CASE_XXX_report.txt
│   └── CASE_XXX_report.pdf
├── graphs/            # Visualizations
│   ├── speaker_comparison_XXX.png
│   ├── tampering_timeline_XXX.png
│   └── confidence_map_XXX.png
└── transcripts/       # Transcription files
    └── transcript_XXX.json
```

---

## Step 5: Python API Usage

For integration into your own code:

```python
from core.auralytics_core import AuralyticsCore

# Initialize
core = AuralyticsCore(case_id="MY_CASE")

# Option 1: Full automated analysis
results = core.run_full_analysis(
    audio_path="evidence.wav",
    reference_audio_path="reference.wav",
    output_format="both"
)

# Option 2: Step-by-step control
core.ingest_audio("evidence.wav", preprocess=True)

# Run individual modules
speaker_result = core.run_speaker_verification("reference.wav")
transcript_result = core.run_transcription(noisy=False)
tampering_result = core.run_tampering_detection()

# Generate report
report = core.generate_report(output_format="both")

# Access results
print(f"Speaker similarity: {speaker_result['similarity_score']:.1%}")
print(f"Transcript: {transcript_result['text']}")
print(f"Tampering verdict: {tampering_result['verdict']}")
```

---

## Common Use Cases

### 1. Speaker Verification Only

```bash
python main.py --audio evidence.wav --reference suspect.wav \
    --skip-transcription --skip-tampering
```

### 2. Transcription Only

```bash
python main.py --audio interview.wav \
    --skip-speaker-verification --skip-tampering
```

### 3. Tampering Detection Only

```bash
python main.py --audio suspicious.wav \
    --skip-speaker-verification --skip-transcription
```

---

## Troubleshooting

### "No module named 'librosa'"

```bash
pip install librosa soundfile
```

### "Audio file not found"

Make sure your audio file path is correct:
```bash
# Use absolute path
python main.py --audio "C:\Users\YourName\audio.wav"

# Or relative path from auralytics directory
python main.py --audio data/audio.wav
```

### "PDF generation failed"

Install reportlab:
```bash
pip install reportlab
```

### Unsupported audio format

Convert to WAV first:
```bash
# Using ffmpeg
ffmpeg -i input.mp3 -ar 16000 -ac 1 output.wav
```

---

## Next Steps

1. **Read the full README.md** for detailed documentation
2. **Customize config.py** for your specific needs
3. **Integrate AI services** (IBM Granite, Watsonx)
4. **Add your own audio processing** algorithms
5. **Build a web UI** using Streamlit or Flask

---

## Need Help?

- Check `README.md` for full documentation
- Review `demo.py` for code examples
- Examine `config.py` for configuration options
- Look at module docstrings for API details

---

**Happy Analyzing! 🎙️🔍**

