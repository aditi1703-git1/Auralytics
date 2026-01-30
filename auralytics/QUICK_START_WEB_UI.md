# 🚀 Auralytics Web UI - Quick Start Guide

## 1️⃣ Start the Server

```bash
python app.py
```

**You should see:**
```
🌐 Web UI Starting...
📍 Access at: http://localhost:5000

IBM Services Status:
✅ IBM Speech-to-Text
✅ IBM Granite AI
✅ IBM Watsonx.governance

* Running on http://127.0.0.1:5000
```

---

## 2️⃣ Open Your Browser

Navigate to:
```
http://localhost:5000
```

---

## 3️⃣ Run Your First Analysis

### **Step-by-Step:**

1. **Click "Start New Analysis"** on the home page

2. **Upload Files:**
   - **Evidence Audio:** Click "Choose File" → Select your audio file
   - **Reference Audio:** (Optional) For speaker verification

3. **Enter Case ID:** (Optional)
   - Leave blank for auto-generated ID
   - Or enter your own: `CASE_001`, `EVIDENCE_2024`, etc.

4. **Select Modules:**
   - ✅ **Speaker Verification** - Compare voices (needs reference audio)
   - ✅ **Transcription** - Convert speech to text
   - ✅ **Tampering Detection** - Detect audio manipulation

5. **Options:**
   - ☐ **Noisy Audio Mode** - Enable for poor quality audio

6. **Click "Start Analysis"**

7. **Monitor Progress:**
   - Progress bar updates every 2 seconds
   - Shows current stage (Initializing, Processing, etc.)
   - Automatically redirects when complete

8. **View Results:**
   - Speaker verification verdict and similarity score
   - Complete transcription
   - Tampering detection with timeline graph
   - Download reports in JSON, TXT, or PDF format

---

## 4️⃣ Download Your Reports

On the results page, click any download button:

- **📗 Download JSON** - Machine-readable data
- **📘 Download TXT** - Human-readable text
- **📕 Download PDF** - Professional report with graphs

**Also download:**
- **📊 Download Timeline Graph** - Tampering visualization PNG

---

## 5️⃣ View Analysis History

Click **"History"** in the navigation menu to see:
- All previous analyses
- Status (Completed, Running, Failed)
- Quick access to results

---

## ⚡ Quick Tips

### **Supported Audio Formats**
- WAV (recommended - fastest)
- MP3
- FLAC
- OGG
- M4A
- AAC

### **File Size Limit**
- Maximum: 100MB per file

### **Processing Time**
- Small files (< 1 min): 30-60 seconds
- Medium files (1-5 min): 1-3 minutes
- Large files (> 5 min): 3-10 minutes

### **If Analysis Seems Stuck**
- Check Flask console for log messages
- Look for progress updates in terminal
- See `WEB_UI_TROUBLESHOOTING.md` for help

---

## 🎯 Example Use Cases

### **Use Case 1: Speaker Verification Only**
1. Upload evidence audio
2. Upload reference audio (known speaker)
3. ✅ Enable "Speaker Verification"
4. ❌ Disable "Transcription" and "Tampering Detection"
5. Start analysis
6. Get similarity score and verdict

### **Use Case 2: Transcription Only**
1. Upload evidence audio
2. ✅ Enable "Transcription"
3. ❌ Disable other modules
4. Start analysis
5. Get text transcript with confidence

### **Use Case 3: Tampering Detection with Timeline**
1. Upload evidence audio
2. ✅ Enable "Tampering Detection"
3. Start analysis
4. View timeline graph showing tampered segments
5. Download graph as PNG

### **Use Case 4: Full Forensic Analysis**
1. Upload both evidence and reference audio
2. ✅ Enable all modules
3. Start analysis
4. Get complete forensic report
5. Download PDF with all results and graphs

---

## 🔍 Understanding Results

### **Speaker Verification**
- **Verdict:** MATCH / NO_MATCH / UNCERTAIN
- **Similarity Score:** 0-100% (higher = more similar)
- **Confidence:** How confident the system is

### **Transcription**
- **Transcript:** Full text of spoken words
- **Word Count:** Number of words detected
- **Confidence:** Transcription accuracy (0-100%)

### **Tampering Detection**
- **Verdict:** AUTHENTIC / TAMPERED / UNCERTAIN
- **Confidence:** Detection confidence (0-100%)
- **Tampered %:** Percentage of audio that's tampered
- **Timeline Graph:** Visual showing where tampering occurred

---

## 📊 Reading the Timeline Graph

The tampering timeline graph shows:

- **X-axis:** Time in seconds
- **Y-axis:** Tampering probability (0 = authentic, 1 = tampered)
- **Green areas:** Authentic segments
- **Red areas:** Tampered segments
- **Horizontal line:** Decision threshold

**Example:**
```
If you see red spikes at 10-15 seconds and 30-35 seconds,
those are the tampered portions of the audio.
```

---

## 🛠️ Troubleshooting

### **Problem: Can't access http://localhost:5000**
**Solution:** Make sure Flask server is running (`python app.py`)

### **Problem: Upload fails**
**Solution:** 
- Check file size < 100MB
- Verify file format is supported
- Try WAV format

### **Problem: Analysis stuck at 20%**
**Solution:**
- Check Flask console for error messages
- Wait longer (large files take time)
- See `WEB_UI_TROUBLESHOOTING.md`

### **Problem: Timeline graph not showing**
**Solution:**
- Make sure "Tampering Detection" was enabled
- Check `outputs/graphs/` directory
- Verify analysis completed (100%)

### **Problem: Download buttons don't work**
**Solution:**
- Verify analysis completed
- Check `outputs/reports/` directory
- Look for case ID in Flask logs

---

## 📁 Where Are My Files?

### **Uploaded Audio**
```
uploads/
├── evidence_abc123.wav
└── reference_abc123.wav
```

### **Generated Reports**
```
outputs/reports/
├── CASE_001_report.json
├── CASE_001_report.txt
└── CASE_001_report.pdf
```

### **Timeline Graphs**
```
outputs/graphs/
└── CASE_001_tampering_timeline.png
```

### **Log Files**
```
outputs/
└── CASE_001.log
```

---

## 🎓 Advanced Features

### **Custom Case IDs**
Use meaningful case IDs for organization:
- `CASE_2024_001`
- `EVIDENCE_SMITH_TRIAL`
- `RECORDING_20240115`

### **Batch Processing**
Process multiple files:
1. Run first analysis
2. While it's running, open new tab
3. Start second analysis
4. Check history page for all results

### **Noisy Audio Mode**
Enable for:
- Poor quality recordings
- Background noise
- Phone recordings
- Old cassette tapes

---

## 📞 Getting Help

### **Check These First:**
1. Flask console logs
2. Browser console (F12)
3. `WEB_UI_TROUBLESHOOTING.md`
4. `WEB_UI_README.md`

### **Verify Services:**
```bash
python verify_ibm_integrations.py
```

### **Test Command Line:**
```bash
python main.py --audio data/demo_evidence.wav --reference data/demo_reference.wav
```

---

## ✅ Success Checklist

After running an analysis, you should have:

- [ ] Results page showing all module outputs
- [ ] Timeline graph visible (if tampering detection enabled)
- [ ] JSON report downloaded
- [ ] TXT report downloaded
- [ ] PDF report downloaded
- [ ] Timeline graph PNG downloaded
- [ ] Files in `outputs/reports/` directory
- [ ] Graph in `outputs/graphs/` directory

---

## 🎉 You're Ready!

**The Auralytics Web UI is now ready for forensic audio analysis!**

**Quick Links:**
- 🌐 Web UI: http://localhost:5000
- 📖 Full Documentation: `WEB_UI_README.md`
- 🔧 Troubleshooting: `WEB_UI_TROUBLESHOOTING.md`
- 📝 Updates: `WEB_UI_UPDATES.md`

---

**Built for the IBM Hackathon** 🏆

**Happy Analyzing!** 🎧

