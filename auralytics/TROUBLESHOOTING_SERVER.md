# 🔧 Server Troubleshooting Guide

## ✅ **Server Status: RUNNING**

The Flask server is running successfully at:
- **http://localhost:5000**
- **http://127.0.0.1:5000**

---

## 🧪 **Test the Server**

### **Step 1: Open Test Page**

I've created a simple test page to verify the server is working.

**Open this URL in your browser:**
```
http://localhost:5000/test
```

**What you should see:**
- A purple gradient page
- "✅ Server is Working!" heading
- Green success boxes
- Buttons to navigate to other pages

**If you see this page:**
✅ The server is working correctly!
✅ The problem is likely browser cache or JavaScript

**If you DON'T see this page:**
❌ There's a connection issue (see troubleshooting below)

---

## 🔍 **Troubleshooting Steps**

### **Problem 1: "This site can't be reached" Error**

**Symptoms:**
- Browser shows "This site can't be reached"
- Or "Unable to connect"
- Or "Connection refused"

**Solutions:**

1. **Check if server is running:**
   - Look at your terminal/command prompt
   - You should see the Auralytics banner and "Running on http://127.0.0.1:5000"

2. **Try different URL:**
   - Instead of `localhost`, try: **http://127.0.0.1:5000**

3. **Check firewall:**
   - Windows Firewall might be blocking port 5000
   - Allow Python through firewall

4. **Restart server:**
   - Press `Ctrl+C` in terminal to stop
   - Run `python app.py` again

---

### **Problem 2: Blank White Page**

**Symptoms:**
- Page loads but shows nothing
- Just a white/blank screen

**Solutions:**

1. **Hard refresh:**
   - Press `Ctrl + F5` (Windows)
   - Or `Cmd + Shift + R` (Mac)

2. **Clear browser cache:**
   - Press `Ctrl + Shift + Delete`
   - Select "Cached images and files"
   - Click "Clear data"
   - Refresh page

3. **Check browser console:**
   - Press `F12`
   - Click "Console" tab
   - Look for red error messages
   - Share the errors with me

4. **Try incognito mode:**
   - Press `Ctrl + Shift + N` (Chrome/Edge)
   - Or `Ctrl + Shift + P` (Firefox)
   - Go to http://localhost:5000

---

### **Problem 3: Page Loads But Buttons Don't Work**

**Symptoms:**
- Page appears but clicking buttons does nothing
- No response when clicking module buttons

**Solutions:**

1. **Hard refresh:**
   - Press `Ctrl + F5`

2. **Check console for JavaScript errors:**
   - Press `F12`
   - Click "Console" tab
   - Look for errors in red
   - Common errors:
     - "jQuery is not defined" → Hard refresh
     - "Uncaught SyntaxError" → JavaScript file corrupted, hard refresh
     - "Failed to load resource" → File not found, check server logs

3. **Verify JavaScript files loaded:**
   - Press `F12`
   - Click "Network" tab
   - Refresh page
   - Look for these files (should show 200 status):
     - `analyze.js`
     - `individual_modules.js`
     - `jquery.min.js`
   - If any show 404, the file is missing

4. **Clear cache and hard refresh:**
   - `Ctrl + Shift + Delete` → Clear cache
   - `Ctrl + F5` → Hard refresh

---

### **Problem 4: "Run Individually" Mode Not Showing**

**Symptoms:**
- Can't see the individual module cards
- Toggle button doesn't work

**Solutions:**

1. **Hard refresh:**
   - `Ctrl + F5`

2. **Check if JavaScript loaded:**
   - Press `F12` → Console
   - You should see: `Individual modules script loaded`
   - If not, the JavaScript file didn't load

3. **Verify file exists:**
   - Check that `static/js/individual_modules.js` exists
   - Check Flask console for any file loading errors

4. **Try test page first:**
   - Go to http://localhost:5000/test
   - If test page works, the server is fine
   - The issue is with the analyze page cache

---

### **Problem 5: Upload Fails**

**Symptoms:**
- Can't upload audio files
- Upload button doesn't work
- Error message when uploading

**Solutions:**

1. **Check file format:**
   - Supported: .wav, .mp3, .flac, .ogg, .m4a, .aac
   - File must be under 100MB

2. **Check uploads folder:**
   - Make sure `uploads/` folder exists
   - Check folder permissions

3. **Check Flask console:**
   - Look for upload errors
   - Common issues:
     - "No such file or directory" → Create uploads folder
     - "Permission denied" → Fix folder permissions

4. **Try smaller file:**
   - Use a small test audio file (< 5MB)

---

### **Problem 6: Module Execution Fails**

**Symptoms:**
- Module button clicked but nothing happens
- Progress bar stuck
- Error message appears

**Solutions:**

1. **Check browser console:**
   - Press `F12` → Console
   - Look for error messages
   - Share the error with me

2. **Check Flask console:**
   - Look for error messages with ❌ emoji
   - Look for stack traces
   - Common errors:
     - "Missing audio_path" → Files not uploaded
     - "Reference audio required" → Need reference for R1
     - "Module execution failed" → Check full error

3. **Try R2 first:**
   - R2 (Transcription) is easiest to test
   - Doesn't need reference audio
   - Should work if files uploaded correctly

4. **Enable Quick Mode:**
   - For R4, make sure "Quick Mode" is checked
   - Prevents timeout issues

---

## 📋 **Diagnostic Checklist**

Use this checklist to diagnose issues:

### **Server Check:**
- [ ] Terminal shows "Running on http://127.0.0.1:5000"
- [ ] No error messages in terminal
- [ ] Can access http://localhost:5000/test
- [ ] Test page shows "Server is Working!"

### **Browser Check:**
- [ ] Hard refresh performed (`Ctrl + F5`)
- [ ] Cache cleared (`Ctrl + Shift + Delete`)
- [ ] Console open (`F12`)
- [ ] No red errors in console
- [ ] JavaScript files loaded (check Network tab)

### **Page Check:**
- [ ] Page loads completely
- [ ] Can see upload buttons
- [ ] Can see mode toggle buttons
- [ ] Can switch to "Run Individually" mode
- [ ] Can see individual module cards

### **Upload Check:**
- [ ] Evidence audio uploaded
- [ ] Reference audio uploaded (for R1)
- [ ] No upload errors in console
- [ ] Files appear in uploads folder

### **Execution Check:**
- [ ] Module button clickable
- [ ] Progress bar appears
- [ ] Console shows logs
- [ ] Flask console shows logs
- [ ] Module completes or shows error

---

## 🎯 **Quick Fixes**

### **Fix 1: Nuclear Option (Clears Everything)**

```
1. Close all browser tabs with localhost:5000
2. Press Ctrl + Shift + Delete
3. Clear "Cached images and files" + "Cookies"
4. Close browser completely
5. Reopen browser
6. Go to http://localhost:5000/test
7. If test page works, go to /analyze
8. Press Ctrl + F5 on analyze page
```

### **Fix 2: Restart Everything**

```
1. Stop Flask server (Ctrl + C in terminal)
2. Close browser
3. Restart Flask: python app.py
4. Wait for "Debugger is active!" message
5. Open browser in incognito mode
6. Go to http://localhost:5000/test
```

### **Fix 3: Different Browser**

```
1. Try Chrome if using Firefox
2. Try Firefox if using Chrome
3. Try Edge if using Chrome/Firefox
4. Fresh browser = no cache issues
```

---

## 📞 **What to Share If Still Not Working**

If none of the above works, please share:

### **1. Browser Console Output:**
```
Press F12 → Console tab → Copy all text → Share with me
```

### **2. Flask Console Output:**
```
Copy the terminal output → Share with me
```

### **3. What You See:**
```
- Screenshot of the page
- Exact error message
- What happens when you click buttons
```

### **4. What URLs Work:**
```
- Does http://localhost:5000/test work? YES/NO
- Does http://localhost:5000 work? YES/NO
- Does http://localhost:5000/analyze work? YES/NO
```

### **5. Browser Info:**
```
- Which browser? (Chrome/Firefox/Edge/Safari)
- Browser version?
- Operating System? (Windows 10/11, Mac, Linux)
```

---

## ✅ **Expected Behavior**

### **Test Page (http://localhost:5000/test):**
- Purple gradient background
- "Server is Working!" heading
- Green success boxes
- Two buttons: "Home Page" and "Analysis Page"
- Console shows: "✅ Test page loaded successfully!"

### **Analyze Page (http://localhost:5000/analyze):**
- Auralytics header
- File upload section
- Mode toggle: "Run All Modules" / "Run Individually"
- When "Run Individually" selected:
  - 4 colored cards appear (Green, Blue, Yellow, Red)
  - Each card has a button
  - Each card has progress bar (hidden initially)

### **Console Logs (When Working):**
```javascript
Individual modules script loaded
Mode changed to: individual
R2 button clicked
Initializing session...
Upload response: {success: true, ...}
Sending R2 request: {...}
R2 response: {status: "success", ...}
```

### **Flask Console (When Working):**
```
=== Individual Module Request ===
🚀 Running individual module R2 for case ...
✅ Audio ingested successfully
▶️  Running R2: Transcription
✅ R2 completed
🎉 Module R2 completed successfully!
```

---

## 🚀 **Next Steps**

1. **First:** Open http://localhost:5000/test
2. **If test page works:** Go to http://localhost:5000/analyze
3. **Hard refresh:** Press `Ctrl + F5`
4. **Open console:** Press `F12`
5. **Try uploading files and running R2**
6. **Share any errors you see**

---

**The server is running fine. The issue is likely browser cache or JavaScript loading. Follow the steps above and let me know what you see!** 🔧

