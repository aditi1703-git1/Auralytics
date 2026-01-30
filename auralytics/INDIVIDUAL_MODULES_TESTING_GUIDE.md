# 🧪 TESTING INDIVIDUAL MODULE EXECUTION

## ❌ **CURRENT ISSUE:**

The individual module buttons (R1, R2, R3, R4) are **NOT calling the backend API**. They appear to be "just for show" and not actually executing the modules.

---

## 🔍 **DIAGNOSIS:**

Looking at the server logs, I can see:
- ✅ Pages load successfully (`GET /analyze HTTP/1.1" 200`)
- ✅ File uploads work (`POST /api/upload HTTP/1.1" 200`)
- ✅ "Run All Modules" works (`POST /api/analyze HTTP/1.1" 200`)
- ❌ **NO requests to `/api/run-module`** when clicking individual module buttons

This means the JavaScript event handlers are either:
1. Not being attached to the buttons
2. Not executing properly
3. Failing silently without sending the API request

---

## 🧪 **HOW TO TEST:**

### **Step 1: Open the Website**
```
http://localhost:5000/analyze
```

### **Step 2: Open Browser Console**
Press **`F12`** → Click **"Console"** tab

### **Step 3: Check if JavaScript Loaded**
You should see:
```javascript
Individual modules script loaded
```

If you DON'T see this, the JavaScript file isn't loading!

### **Step 4: Upload Audio File**
- Click "Choose File" for Evidence Audio
- Select any audio file (e.g., `data/demo_evidence.wav`)

### **Step 5: Switch to Individual Mode**
- Click the **"Run Individually"** radio button
- You should see 4 colored cards appear

### **Step 6: Click R2 Button**
- Click the **"Run Transcription"** button (blue card)
- You should see an alert: "R2 button clicked! Check console for details."

### **Step 7: Check Console**
You should see:
```javascript
=== R2 BUTTON CLICKED ===
Initializing session...
Evidence file: File {...}
Case ID input: ...
Generated case ID: CASE_...
Uploading files...
Upload response: {...}
Session initialized: {...}
Sending R2 request: {...}
```

### **Step 8: Check Server Logs**
In the Flask terminal, you should see:
```
127.0.0.1 - - [06/Nov/2025 10:XX:XX] "POST /api/run-module HTTP/1.1" 200 -
2025-11-06 10:XX:XX - WebUI - INFO - === Individual Module Request ===
2025-11-06 10:XX:XX - WebUI - INFO - Module: r2, Case ID: CASE_...
2025-11-06 10:XX:XX - WebUI - INFO - Ingesting audio: uploads/...
2025-11-06 10:XX:XX - WebUI - INFO - Running R2: Transcription
2025-11-06 10:XX:XX - WebUI - INFO - R2 completed
```

---

## ❌ **IF IT DOESN'T WORK:**

### **Problem 1: No Alert Appears**
**Cause:** JavaScript file not loaded or event handler not attached

**Solution:**
1. Hard refresh: `Ctrl + F5`
2. Check console for errors
3. Verify `individual_modules.js` is loaded in Network tab (F12 → Network)

### **Problem 2: Alert Appears but No Console Logs**
**Cause:** JavaScript error in `initializeIndividualSession()`

**Solution:**
1. Check console for red error messages
2. Look for "Session initialization failed" alert
3. Check if file upload is working

### **Problem 3: Console Shows Logs but No Server Request**
**Cause:** AJAX request failing or not being sent

**Solution:**
1. Check Network tab (F12 → Network)
2. Look for `/api/run-module` request
3. Check if request is being blocked or failing

### **Problem 4: Server Request Sent but Returns Error**
**Cause:** Backend error

**Solution:**
1. Check Flask terminal for error messages
2. Look for traceback in server logs
3. Check if audio file path is correct

---

## 🔧 **DEBUGGING STEPS:**

### **1. Verify JavaScript is Loaded**
Open console and type:
```javascript
typeof initializeIndividualSession
```

Should return: `"function"`

If it returns `"undefined"`, the JavaScript file isn't loaded!

### **2. Manually Test Session Initialization**
Open console and type:
```javascript
initializeIndividualSession()
```

Check what happens. Does it return `true` or `false`?

### **3. Manually Test API Call**
Open console and type:
```javascript
$.ajax({
    url: '/api/run-module',
    type: 'POST',
    contentType: 'application/json',
    data: JSON.stringify({
        module: 'r2',
        case_id: 'TEST_MANUAL',
        audio_path: 'uploads/test.mp3',
        noisy: false
    }),
    success: function(response) {
        console.log('SUCCESS:', response);
    },
    error: function(xhr) {
        console.error('ERROR:', xhr);
    }
});
```

This will test if the API endpoint is working.

### **4. Check if Buttons Exist**
Open console and type:
```javascript
$('#runR2Btn').length
```

Should return: `1`

If it returns `0`, the button doesn't exist in the DOM!

### **5. Check if Event Handler is Attached**
Open console and type:
```javascript
$._data($('#runR2Btn')[0], 'events')
```

Should show: `{click: Array(1)}`

If it's `undefined`, the event handler isn't attached!

---

## 🎯 **EXPECTED BEHAVIOR:**

When individual module execution is working correctly:

1. **Click R2 button** → Alert appears
2. **Console shows** → Detailed logs of session init and API call
3. **Server logs show** → Request received and module executed
4. **Progress bar** → Fills from 10% → 100%
5. **Result appears** → Shows confidence % and transcription text

---

## 📊 **CURRENT STATUS:**

Based on server logs analysis:
- ✅ Server is running
- ✅ Pages load correctly
- ✅ JavaScript files are served
- ✅ File upload works
- ✅ "Run All Modules" works
- ❌ **Individual module buttons don't send API requests**

**Next Step:** Test with the alert I just added to see if the button click is even being detected.

---

## 🚨 **ACTION REQUIRED:**

Please do the following and report back:

1. **Hard refresh** the analyze page (`Ctrl + F5`)
2. **Upload an audio file**
3. **Click "Run Individually"**
4. **Click "Run Transcription"** (R2 button)
5. **Tell me:**
   - Did you see an alert?
   - What does the console show?
   - What does the Flask terminal show?
   - Did the progress bar appear?

This will help me understand exactly where the problem is!

