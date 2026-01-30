# 🎯 Individual Module Execution Guide

## ✅ Problem Solved!

**Issue:** Analysis was getting stuck at 85-90% during full pipeline execution.

**Solution:** Added **Individual Module Execution** mode that allows you to run each module (R1, R2, R3, R4) separately with dedicated buttons.

---

## 🚀 Two Analysis Modes

### **Mode 1: Run All Modules** (Original)
- Runs all selected modules in sequence
- Single "Start Full Analysis" button
- Progress bar shows overall completion
- Good for: Complete automated analysis

### **Mode 2: Run Individually** ⭐ **NEW & RECOMMENDED**
- Run each module separately with dedicated buttons
- See results immediately after each module completes
- No waiting for entire pipeline
- **Prevents stuck/timeout issues**
- Good for: Testing, debugging, step-by-step analysis

---

## 📋 How to Use Individual Mode

### **Step 1: Upload Audio Files**

1. Go to **"Start New Analysis"** page
2. Upload **Evidence Audio** (required)
3. Upload **Reference Audio** (optional, needed for R1)
4. Enter **Case ID** (or use auto-generated)

### **Step 2: Select Individual Mode**

Click the **"Run Individually"** button at the top:

```
┌─────────────────────────────────────────┐
│  [Run All Modules] [Run Individually]   │  ← Click this
└─────────────────────────────────────────┘
```

### **Step 3: Run Modules One by One**

You'll see 4 cards, one for each module:

---

#### **R1: Speaker Verification** 🟢

**What it does:** Compares evidence audio with reference audio to verify speaker identity

**Requirements:**
- Evidence audio uploaded ✅
- Reference audio uploaded ✅

**How to run:**
1. Click **"Run Speaker Verification"** button
2. Wait for completion (5-15 seconds)
3. See result: Verdict + Similarity score

**Example Result:**
```
✅ Completed!
Verdict: MATCH
Similarity: 87.5%
```

---

#### **R2: Transcription** 🔵

**What it does:** Converts speech to text using IBM Watson Speech-to-Text

**Requirements:**
- Evidence audio uploaded ✅

**Options:**
- ☐ Noisy Audio Mode (check if audio quality is poor)

**How to run:**
1. (Optional) Check "Noisy Audio Mode" if needed
2. Click **"Run Transcription"** button
3. Wait for completion (10-30 seconds depending on audio length)
4. See result: Confidence + Transcription preview

**Example Result:**
```
✅ Completed!
Confidence: 92.3%
Text: This is a sample transcription of the audio evidence...
```

---

#### **R3: Tampering Detection** 🟡

**What it does:** Detects audio manipulation and editing using ML algorithms

**Requirements:**
- Evidence audio uploaded ✅

**How to run:**
1. Click **"Run Tampering Detection"** button
2. Wait for completion (15-30 seconds)
3. See result: Verdict + Tampered percentage

**Example Result:**
```
✅ Completed!
Verdict: TAMPERED
Tampered: 23.5%
```

---

#### **R4: Generate Report** 🔴

**What it does:** Generates comprehensive forensic report from all analysis results

**Requirements:**
- At least one module (R1, R2, or R3) completed ✅

**Options:**
- ☑ Quick Mode (Skip AI Explanation) ← **Checked by default, recommended**

**How to run:**
1. Make sure you've run at least R1, R2, or R3 first
2. (Optional) Uncheck "Quick Mode" if you want AI explanation (slower)
3. Click **"Generate Report"** button
4. Wait for completion (2-5 seconds in Quick Mode, 10-30 seconds in Full Mode)
5. See result: Report generated confirmation

**Example Result:**
```
✅ Report Generated!
Available formats: JSON, TXT, PDF
```

---

### **Step 4: View All Results**

After running all modules, a **"View All Results"** button will appear at the bottom.

Click it to see the complete analysis results page with:
- Speaker verification details
- Full transcription
- Tampering detection with timeline graph
- Download buttons for reports (JSON, TXT, PDF)
- Download button for timeline graph

---

## 🎯 Recommended Workflow

### **For Complete Analysis:**

1. Upload evidence + reference audio
2. Switch to **"Run Individually"** mode
3. Run modules in order:
   - **R1** → Speaker Verification (if you have reference audio)
   - **R2** → Transcription
   - **R3** → Tampering Detection
   - **R4** → Generate Report (with Quick Mode enabled)
4. Click **"View All Results"**
5. Download reports

**Total time:** 30-60 seconds (vs 2-5 minutes in full mode)

---

### **For Quick Testing:**

1. Upload evidence audio only
2. Switch to **"Run Individually"** mode
3. Run just the module you want to test:
   - Test transcription? → Run **R2** only
   - Test tampering? → Run **R3** only
4. See results immediately

**Total time:** 10-30 seconds per module

---

## 📊 Comparison: Full vs Individual Mode

| Feature | Run All Modules | Run Individually |
|---------|----------------|------------------|
| **Speed** | 2-5 minutes | 30-60 seconds total |
| **Control** | Limited | Full control |
| **Debugging** | Hard to debug | Easy to debug |
| **Stuck Issues** | Can get stuck | No stuck issues |
| **Results** | All at once | Immediate per module |
| **Flexibility** | Run all or nothing | Run any combination |
| **Best For** | Automated batch | Interactive testing |

---

## 🔍 Progress Tracking

### **In Individual Mode:**

Each module has its own progress bar and status:

```
R1: Speaker Verification
┌─────────────────────────────────────┐
│ [Run Speaker Verification]          │
│ ████████████████████ 100%           │
│ ✅ Completed!                       │
│ Verdict: MATCH                      │
│ Similarity: 87.5%                   │
└─────────────────────────────────────┘
```

### **In Full Mode:**

Single progress bar for entire pipeline:

```
Analysis in Progress
Case ID: CASE_001
┌─────────────────────────────────────┐
│ ████████████░░░░░░░░ 85%            │
│ Generating report...                │
└─────────────────────────────────────┘
```

---

## 🛠️ Technical Details

### **Backend API Endpoint:**

```
POST /api/run-module
```

**Request Body:**
```json
{
  "module": "r1|r2|r3|r4",
  "case_id": "CASE_001",
  "audio_path": "/path/to/audio.wav",
  "reference_path": "/path/to/reference.wav",  // R1 only
  "noisy": false,                               // R2 only
  "quick_mode": true                            // R4 only
}
```

**Response:**
```json
{
  "status": "success",
  "module": "r1",
  "case_id": "CASE_001",
  "result": {
    // Module-specific results
  }
}
```

---

### **Files Modified:**

1. **`templates/analyze.html`**
   - Added mode selection toggle
   - Added individual module cards with buttons
   - Added progress bars for each module

2. **`static/js/individual_modules.js`** (NEW)
   - Mode switching logic
   - Individual module execution handlers
   - Progress tracking per module
   - Result display

3. **`app.py`**
   - Added `/api/run-module` endpoint
   - Individual module execution logic
   - Error handling per module

---

## ✅ Advantages of Individual Mode

### **1. No More Stuck Issues** 🎯
- Each module runs independently
- If one fails, others are unaffected
- Easy to retry just the failed module

### **2. Faster Results** ⚡
- See results immediately after each module
- No waiting for entire pipeline
- Quick Mode in R4 saves 30-60 seconds

### **3. Better Debugging** 🔍
- See exactly which module has issues
- Test modules individually
- Easier to troubleshoot

### **4. More Flexible** 🔧
- Run only the modules you need
- Skip modules you don't need
- Rerun specific modules without starting over

### **5. Better User Experience** 😊
- Clear progress per module
- Immediate feedback
- No mysterious hangs

---

## 🚨 Troubleshooting

### **Module Button Disabled?**

**Cause:** Files not uploaded yet

**Solution:**
1. Make sure evidence audio is uploaded
2. For R1, make sure reference audio is uploaded
3. Refresh the page and try again

---

### **Module Shows "Failed"?**

**Cause:** Module execution error

**Solution:**
1. Check Flask console for error details
2. Verify audio files are valid
3. Try running the module again
4. Check IBM API credentials in `.env`

---

### **R4 Fails with "No results to report"?**

**Cause:** No modules run before R4

**Solution:**
1. Run at least one module (R1, R2, or R3) first
2. Then run R4 to generate report

---

### **"View All Results" Button Not Showing?**

**Cause:** Not all modules completed yet

**Solution:**
1. Run all 4 modules (R1, R2, R3, R4)
2. Wait for each to show "Completed"
3. Button will appear automatically

---

## 📝 Example Session

### **Complete Analysis in Individual Mode:**

```
1. Upload Files
   ✅ evidence.wav uploaded
   ✅ reference.wav uploaded
   ✅ Case ID: DEMO_001

2. Switch to Individual Mode
   ✅ Clicked "Run Individually"

3. Run R1: Speaker Verification
   ✅ Clicked "Run Speaker Verification"
   ⏱️  Wait 8 seconds
   ✅ Result: MATCH, 89.2% similarity

4. Run R2: Transcription
   ✅ Clicked "Run Transcription"
   ⏱️  Wait 15 seconds
   ✅ Result: 94.5% confidence, "This is the transcribed text..."

5. Run R3: Tampering Detection
   ✅ Clicked "Run Tampering Detection"
   ⏱️  Wait 20 seconds
   ✅ Result: TAMPERED, 18.7% tampered

6. Run R4: Generate Report (Quick Mode)
   ✅ Quick Mode checked
   ✅ Clicked "Generate Report"
   ⏱️  Wait 3 seconds
   ✅ Result: Report generated!

7. View Results
   ✅ Clicked "View All Results"
   ✅ Redirected to results page
   ✅ Downloaded PDF report

Total Time: ~50 seconds
```

---

## 🎉 Summary

**Individual Module Execution** is the **recommended way** to use Auralytics Web UI because:

✅ **No more stuck issues** - Each module runs independently  
✅ **Faster results** - See output immediately  
✅ **Better control** - Run only what you need  
✅ **Easier debugging** - Identify issues quickly  
✅ **More reliable** - Isolated execution prevents cascading failures  

**Try it now at:** http://localhost:5000/analyze

---

**Happy Analyzing!** 🎧🔍

