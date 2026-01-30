# 🔧 Auralytics Web UI - Troubleshooting Guide

## Issue: Analysis Stuck at 20% Progress

### Symptoms
- Upload files successfully
- Progress bar reaches 20%
- Analysis appears to hang/freeze
- No further progress updates

### Root Causes & Solutions

#### 1. **Audio File Processing Taking Time**

**Cause:** Large audio files or complex processing can take several minutes.

**Solution:**
- Check the Flask console/terminal for log messages
- Look for messages like:
  ```
  INFO - Initializing AuralyticsCore for case CASE_XXX
  INFO - Core initialized, progress: 20%
  INFO - Ingesting audio: uploads/evidence.wav
  INFO - Audio ingested, progress: 30%
  INFO - Running speaker verification...
  ```

**Expected Timeline:**
- Small files (< 1 minute): 30-60 seconds
- Medium files (1-5 minutes): 1-3 minutes
- Large files (> 5 minutes): 3-10 minutes

#### 2. **Missing Audio Files**

**Cause:** Audio files not properly uploaded or paths incorrect.

**Solution:**
- Check `uploads/` directory exists
- Verify files were uploaded successfully
- Check Flask logs for file upload confirmation

#### 3. **Module Import Errors**

**Cause:** Missing dependencies or module import failures.

**Solution:**
```bash
# Check all dependencies are installed
pip install -r requirements.txt

# Verify modules can be imported
python -c "from modules.r1_speaker_verification import SpeakerVerificationModule"
python -c "from modules.r2_transcription import TranscriptionModule"
python -c "from modules.r3_tampering_detection import TamperingDetectionModule"
```

#### 4. **IBM API Timeouts**

**Cause:** IBM Speech-to-Text or Granite API calls timing out.

**Solution:**
- Check IBM service status:
  ```bash
  python verify_ibm_integrations.py
  ```
- Verify internet connectivity
- Check API keys are valid in `.env` file

#### 5. **Memory Issues**

**Cause:** Large audio files consuming too much memory.

**Solution:**
- Use smaller audio files for testing
- Increase system RAM
- Process shorter audio segments

---

## Debugging Steps

### Step 1: Check Flask Console Logs

**What to look for:**
```
INFO - Starting analysis for job abc123, case CASE_001
INFO - Initializing AuralyticsCore for case CASE_001
INFO - Core initialized, progress: 20%
INFO - Ingesting audio: uploads/evidence.wav
INFO - Audio ingested, progress: 30%
INFO - Running speaker verification with reference: uploads/reference.wav
INFO - Speaker verification complete, progress: 50%
INFO - Running transcription (noisy=False)
INFO - Transcription complete, progress: 70%
INFO - Running tampering detection
INFO - Tampering detection complete, progress: 85%
INFO - Generating forensic report
INFO - Report generated, progress: 100%
INFO - Analysis completed successfully for job abc123
```

**If stuck at 20%:**
- Look for error messages after "Core initialized, progress: 20%"
- Check if "Ingesting audio" message appears
- Look for Python exceptions or tracebacks

### Step 2: Test Individual Modules

**Test speaker verification:**
```bash
python run_r1_speaker.py data/demo_evidence.wav data/demo_reference.wav
```

**Test transcription:**
```bash
python run_r2_stt.py data/demo_evidence.wav
```

**Test tampering detection:**
```bash
python run_r3_tampering.py data/demo_evidence.wav
```

**If any module fails:**
- Note the error message
- Check module dependencies
- Verify audio file format

### Step 3: Check Audio File Format

**Supported formats:**
- WAV (recommended)
- MP3
- FLAC
- OGG
- M4A
- AAC

**Verify audio file:**
```bash
# Windows
Get-Item "uploads\evidence.wav" | Select-Object Name, Length

# Check with librosa
python -c "import librosa; y, sr = librosa.load('uploads/evidence.wav'); print(f'Duration: {len(y)/sr:.2f}s, SR: {sr}Hz')"
```

### Step 4: Enable Debug Mode

**Add more logging to app.py:**

Already implemented! Check the Flask console for detailed logs.

### Step 5: Test with Demo Files

**Use known-good demo files:**
```bash
# Copy demo files to uploads
copy data\demo_evidence.wav uploads\test_evidence.wav
copy data\demo_reference.wav uploads\test_reference.wav
```

Then test via web UI with these files.

---

## Common Error Messages

### Error: "No audio ingested. Call ingest_audio() first."

**Cause:** Audio file not loaded properly.

**Solution:**
- Check file path is correct
- Verify file exists in uploads/ directory
- Check file permissions

### Error: "IBM Speech-to-Text API failed"

**Cause:** IBM STT service unavailable or API key invalid.

**Solution:**
- Run `python verify_ibm_integrations.py`
- Check `.env` file has correct IBM_STT_API_KEY
- Verify internet connectivity

### Error: "Model not found: ibm/granite-..."

**Cause:** IBM Granite model not available.

**Solution:**
- Already fixed! Using `ibm/granite-3-8b-instruct`
- Verify IBM_GRANITE_PROJECT_ID in `.env`

### Error: "Token limit exceeded"

**Cause:** Input to Granite AI too large.

**Solution:**
- Already fixed! Input truncation implemented
- For very large files, disable Granite AI temporarily

---

## Performance Optimization

### 1. **Use WAV Format**
- Fastest processing
- No decoding overhead
- Recommended for production

### 2. **Disable Unused Modules**
- Uncheck modules you don't need
- Speeds up analysis significantly

### 3. **Process Shorter Clips**
- Test with 30-60 second clips first
- Verify everything works
- Then process longer files

### 4. **Enable Noisy Audio Mode Only When Needed**
- Adds extra processing time
- Only use for poor quality audio

---

## Timeline Graph Issues

### Graph Not Displaying

**Symptoms:**
- Results page shows "Timeline visualization not available"
- Graph image fails to load

**Solutions:**

1. **Check graph file exists:**
   ```bash
   dir outputs\graphs\CASE_*_tampering_timeline.png
   ```

2. **Verify tampering detection ran:**
   - Check "Tampering Detection" checkbox was enabled
   - Look for tampering results in output

3. **Check graph generation:**
   ```bash
   # Look for graph in outputs
   Get-ChildItem -Path outputs\graphs -Recurse
   ```

4. **Manual graph generation:**
   ```bash
   python run_r3_tampering.py data/demo_evidence.wav
   # Check outputs/graphs/ for generated graph
   ```

### Graph Download Not Working

**Solution:**
- Click "Download Timeline Graph" button
- Check browser downloads folder
- File should be named: `CASE_XXX_tampering_timeline.png`

---

## Report Download Issues

### Reports Not Found

**Symptoms:**
- Click download button
- Get "Report not found" error

**Solutions:**

1. **Check reports directory:**
   ```bash
   dir outputs\reports\CASE_*
   ```

2. **Verify report generation:**
   - Check analysis completed (100% progress)
   - Look for "Report generated" in logs

3. **Check case ID matches:**
   - Note the case ID from results page
   - Verify it matches files in outputs/reports/

### PDF Generation Fails

**Cause:** ReportLab not installed or PDF generation error.

**Solution:**
```bash
pip install reportlab
```

---

## Browser Console Errors

### Open Browser Console
- **Chrome/Edge:** Press F12 → Console tab
- **Firefox:** Press F12 → Console tab

### Common Console Errors

**Error: "Failed to fetch"**
- Flask server not running
- Wrong URL/port
- CORS issue (shouldn't happen with same-origin)

**Error: "404 Not Found"**
- API endpoint doesn't exist
- Check Flask routes are registered

**Error: "500 Internal Server Error"**
- Python exception in Flask
- Check Flask console for traceback

---

## Quick Fixes

### 1. Restart Flask Server
```bash
# Stop server (Ctrl+C in terminal)
# Start again
python app.py
```

### 2. Clear Browser Cache
- Hard refresh: Ctrl+Shift+R (Windows)
- Or clear browser cache completely

### 3. Check File Permissions
```bash
# Ensure uploads directory is writable
icacls uploads
```

### 4. Verify All Services
```bash
python verify_ibm_integrations.py
```

### 5. Test Command Line
```bash
# If web UI fails, try command line
python main.py --audio data/demo_evidence.wav --reference data/demo_reference.wav --case-id TEST_WEB_UI
```

---

## Getting Help

### Information to Provide

When reporting issues, include:

1. **Flask Console Output**
   - Copy all log messages
   - Include any error tracebacks

2. **Browser Console Output**
   - Open F12 → Console
   - Copy any error messages

3. **System Information**
   - Python version: `python --version`
   - OS: Windows/Linux/Mac
   - RAM available

4. **Audio File Details**
   - File format (WAV, MP3, etc.)
   - File size
   - Duration

5. **Steps to Reproduce**
   - What you clicked
   - What you expected
   - What actually happened

---

## Success Indicators

### Analysis Working Correctly

**You should see:**

1. **Progress updates every 2 seconds:**
   - 10% → 20% → 30% → 50% → 70% → 85% → 100%

2. **Flask console logs:**
   - Each module starting and completing
   - No error messages
   - "Analysis completed successfully"

3. **Results page displays:**
   - Speaker verification results
   - Transcription text
   - Tampering detection verdict
   - Timeline graph image
   - Download buttons enabled

4. **Files created:**
   - `outputs/reports/CASE_XXX_report.json`
   - `outputs/reports/CASE_XXX_report.txt`
   - `outputs/reports/CASE_XXX_report.pdf`
   - `outputs/graphs/CASE_XXX_tampering_timeline.png`

---

## Still Having Issues?

### Last Resort Debugging

1. **Enable maximum logging:**
   - Check Flask console continuously
   - Look for where it stops

2. **Test with minimal options:**
   - Upload only evidence file
   - Enable only ONE module
   - See which module causes the hang

3. **Check system resources:**
   - Task Manager → Performance
   - Ensure CPU/RAM not maxed out

4. **Try different audio file:**
   - Use demo files first
   - Then try your files

5. **Reinstall dependencies:**
   ```bash
   pip uninstall -y Flask librosa numpy scipy
   pip install -r requirements.txt
   ```

---

**Remember:** Most "stuck at 20%" issues are actually just the analysis taking time. Check the Flask console logs to see actual progress!

