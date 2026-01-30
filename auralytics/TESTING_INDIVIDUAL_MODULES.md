# 🧪 Testing Individual Module Execution

## ✅ All Changes Applied Successfully!

The individual module execution feature has been fully implemented with enhanced logging and error handling.

---

## 🔍 How to Test

### **Step 1: Open the Web UI**

1. Make sure Flask server is running (it should be!)
2. Open your browser
3. Go to: **http://localhost:5000/analyze**
4. **Press Ctrl+F5** (or Cmd+Shift+R on Mac) to hard refresh and clear cache

### **Step 2: Open Browser Console**

**IMPORTANT:** Open the browser developer console to see detailed logs:

- **Chrome/Edge:** Press `F12` or `Ctrl+Shift+I`
- **Firefox:** Press `F12` or `Ctrl+Shift+K`
- **Safari:** Press `Cmd+Option+I`

Click on the **"Console"** tab to see JavaScript logs.

### **Step 3: Upload Audio Files**

1. Click **"Choose File"** for Evidence Audio
2. Select your audio file (e.g., `auralytics\data\demo_evidence.wav`)
3. Click **"Choose File"** for Reference Audio (optional)
4. Select reference file (e.g., `auralytics\data\demo_reference.wav`)
5. Enter a Case ID or leave blank for auto-generated

### **Step 4: Switch to Individual Mode**

1. Look for the mode toggle buttons at the top
2. Click **"Run Individually"** button
3. You should see the individual module cards appear

**In the console, you should see:**
```
Individual modules script loaded
Mode changed to: individual
```

### **Step 5: Test Each Module**

#### **Test R2 First (Easiest - No Reference Required)**

1. Scroll to the **R2: Transcription** card (blue)
2. Click **"Run Transcription"** button

**In the browser console, you should see:**
```
R2 button clicked
Initializing session...
Evidence file: File {...}
Reference file: File {...}
Case ID input: ...
Generated case ID: CASE_...
Uploading files...
Upload response: {success: true, evidence_path: "...", reference_path: "..."}
Session initialized: {caseId: "...", audioPath: "...", referencePath: "..."}
Sending R2 request: {module: "r2", case_id: "...", audio_path: "...", noisy: false}
R2 response: {status: "success", module: "r2", ...}
```

**In the Flask console, you should see:**
```
=== Individual Module Request ===
Request data: {'module': 'r2', 'case_id': '...', 'audio_path': '...', 'noisy': False}
Module: r2, Case ID: ...
Audio path: ...
🚀 Running individual module R2 for case ...
Initializing AuralyticsCore...
Ingesting audio: ...
✅ Audio ingested successfully
▶️  Running R2: Transcription (noisy=False)
✅ R2 completed
🎉 Module R2 completed successfully!
```

**On the page, you should see:**
- Progress bar fills to 100%
- Green checkmark with "Completed!"
- Alert box showing confidence and transcription text

---

#### **Test R1 (Requires Reference Audio)**

1. Make sure you uploaded reference audio
2. Scroll to the **R1: Speaker Verification** card (green)
3. Click **"Run Speaker Verification"** button

**Expected behavior:** Same as R2, but with speaker verification results

---

#### **Test R3 (Tampering Detection)**

1. Scroll to the **R3: Tampering Detection** card (yellow)
2. Click **"Run Tampering Detection"** button

**Expected behavior:** Shows tampering verdict and percentage

---

#### **Test R4 (Report Generation)**

1. Make sure you've run at least one module (R1, R2, or R3) first
2. Scroll to the **R4: Generate Report** card (red)
3. Make sure "Quick Mode" is checked (recommended)
4. Click **"Generate Report"** button

**Expected behavior:** Report generated in 2-5 seconds

---

## 🐛 Troubleshooting

### **Problem: Nothing happens when I click a button**

**Check:**
1. Did you hard refresh the page? (Ctrl+F5)
2. Is the browser console showing any errors?
3. Did you upload audio files first?

**Solution:**
1. Hard refresh: `Ctrl+F5` (Windows) or `Cmd+Shift+R` (Mac)
2. Check console for JavaScript errors
3. Make sure files are uploaded before clicking module buttons

---

### **Problem: "Please upload evidence audio first!" alert**

**Cause:** No audio file selected

**Solution:**
1. Click "Choose File" for Evidence Audio
2. Select a valid audio file (.wav, .mp3, etc.)
3. Try clicking the module button again

---

### **Problem: Upload fails with error**

**Check Flask console for:**
```
Upload failed: ...
```

**Common causes:**
- Invalid file type (must be .wav, .mp3, .flac, .ogg, .m4a, .aac)
- File too large (max 100MB)
- File path issues

**Solution:**
1. Use a valid audio file format
2. Make sure file is under 100MB
3. Try a different audio file

---

### **Problem: Module execution fails**

**Check Flask console for:**
```
❌ Module execution failed: ...
```

**Common causes:**
- Audio file not found
- Module-specific errors (e.g., R1 needs reference audio)
- IBM API issues

**Solution:**
1. Check the error message in Flask console
2. For R1: Make sure reference audio is uploaded
3. For R4: Make sure at least one other module ran first
4. Check IBM API credentials in `.env`

---

### **Problem: "Run Individually" button doesn't show cards**

**Check:**
1. Did you hard refresh? (Ctrl+F5)
2. Is JavaScript loaded? Check console for errors
3. Is jQuery loaded?

**Solution:**
1. Hard refresh the page
2. Check browser console for errors
3. Make sure `individual_modules.js` is loaded (check Network tab)

---

### **Problem: Progress bar stuck at 10%**

**Check Flask console for:**
- Module execution logs
- Error messages

**Common causes:**
- Module execution error
- Audio processing issue
- API timeout

**Solution:**
1. Check Flask console for detailed error
2. Try with a smaller/simpler audio file
3. Enable Quick Mode for R4

---

## 📊 Expected Console Output

### **Browser Console (Success)**

```javascript
Individual modules script loaded
R2 button clicked
Initializing session...
Evidence file: File {name: "demo_evidence.wav", ...}
Reference file: File {name: "demo_reference.wav", ...}
Case ID input: TEST_001
Generated case ID: TEST_001
Uploading files...
Upload response: {success: true, evidence_path: "uploads/...", reference_path: "uploads/..."}
Session initialized: {caseId: "TEST_001", audioPath: "uploads/...", referencePath: "uploads/..."}
Sending R2 request: {module: "r2", case_id: "TEST_001", audio_path: "uploads/...", noisy: false}
R2 response: {status: "success", module: "r2", case_id: "TEST_001", result: {...}}
```

### **Flask Console (Success)**

```
=== Individual Module Request ===
Request data: {'module': 'r2', 'case_id': 'TEST_001', 'audio_path': 'uploads/...', 'noisy': False}
Module: r2, Case ID: TEST_001
Audio path: uploads/...
Reference path: None
🚀 Running individual module R2 for case TEST_001
Initializing AuralyticsCore...
Ingesting audio: uploads/...
✅ Audio ingested successfully
▶️  Running R2: Transcription (noisy=False)
✅ R2 completed
🎉 Module R2 completed successfully!
Sending response: {'status': 'success', 'module': 'r2', 'case_id': 'TEST_001', 'result': {...}}
127.0.0.1 - - [06/Nov/2025 ...] "POST /api/run-module HTTP/1.1" 200 -
```

---

## ✅ Success Indicators

### **Visual Indicators:**

1. **Progress bar** fills to 100%
2. **Green checkmark** appears
3. **Result summary** shows in alert box
4. **Button** re-enables after completion

### **Console Indicators:**

**Browser:**
- No JavaScript errors
- "R2 response: {status: 'success', ...}" message

**Flask:**
- "🎉 Module R2 completed successfully!" message
- HTTP 200 response code

---

## 🎯 Quick Test Checklist

Use this checklist to verify everything works:

- [ ] Server running at http://localhost:5000
- [ ] Page loads without errors
- [ ] Hard refresh performed (Ctrl+F5)
- [ ] Browser console open and showing logs
- [ ] Evidence audio uploaded successfully
- [ ] Reference audio uploaded (for R1)
- [ ] "Run Individually" mode selected
- [ ] Individual module cards visible
- [ ] R2 button clickable
- [ ] R2 executes successfully
- [ ] R2 shows results
- [ ] R1 executes successfully (if reference uploaded)
- [ ] R3 executes successfully
- [ ] R4 executes successfully
- [ ] "View All Results" button appears
- [ ] Results page loads correctly

---

## 📝 Test with Demo Files

If you have demo files in `auralytics\data\`:

```
Evidence: auralytics\data\demo_evidence.wav
Reference: auralytics\data\demo_reference.wav
```

**Expected Results:**

**R1 (Speaker Verification):**
- Verdict: MATCH or NO_MATCH
- Similarity: 70-95%

**R2 (Transcription):**
- Confidence: 80-95%
- Text: Transcribed speech

**R3 (Tampering Detection):**
- Verdict: AUTHENTIC or TAMPERED
- Tampered: 0-30%

**R4 (Report Generation):**
- Report generated successfully
- Files created in `outputs/reports/`

---

## 🔧 Advanced Debugging

### **Enable Verbose Logging:**

The code already has extensive logging. Check:

1. **Browser Console** - JavaScript execution
2. **Flask Console** - Backend execution
3. **Network Tab** - API requests/responses

### **Check Network Tab:**

1. Open Developer Tools (F12)
2. Go to "Network" tab
3. Click a module button
4. Look for `/api/run-module` request
5. Check:
   - Request payload
   - Response status (should be 200)
   - Response data

### **Common Network Issues:**

**404 Not Found:**
- Endpoint doesn't exist
- Check URL is `/api/run-module`

**400 Bad Request:**
- Missing parameters
- Check request payload has module, case_id, audio_path

**500 Internal Server Error:**
- Backend execution error
- Check Flask console for traceback

---

## 🎉 Summary

**All changes have been applied:**

✅ Enhanced JavaScript with detailed logging  
✅ Enhanced backend with detailed logging  
✅ Better error handling throughout  
✅ Session initialization with case ID generation  
✅ File upload verification  
✅ Individual module execution  
✅ Progress tracking per module  
✅ Result display per module  

**Now test it:**

1. **Hard refresh** the page (Ctrl+F5)
2. **Open console** (F12)
3. **Upload files**
4. **Click "Run Individually"**
5. **Click module buttons**
6. **Watch the magic happen!** ✨

---

**If you still have issues, check the console logs and share them with me!**

