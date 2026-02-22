# CASE Zero-Trust Security - Testing & Verification Checklist

## 🔍 Pre-Test Verification

Before running the application, verify all files are in place:

### Required New File
- [ ] `static/js/crypto_client.js` exists (250+ lines)

### Modified Files
- [ ] `static/js/admin.js` - handleIngest() updated
- [ ] `templates/admin_dashboard.html` - crypto_client.js script tag added
- [ ] `api/routes.py` - /ingest endpoint security checks added
- [ ] `services/ingest_service.py` - ingest_document_encrypted() method added

---

## 🚀 Startup Test

### Step 1: Start Application

```bash
# Navigate to project directory
cd "C:\Users\vikes\Desktop\Axiom X\CASE-SecureSearch"

# Run Flask app
python app.py
```

**Expected Output:**
```
================================================
CASE - Context-Aware Secure String Matching
================================================
[*] Loading encryption key...
[+] Master key loaded (32 bytes for AES-256)
[*] Initializing AES-256 encryptor...
[+] AES-256 encryptor ready
...
[+] API routes registered
Running on http://127.0.0.1:5000
```

### Step 2: Open Browser

```
URL: http://localhost:5000
```

**Expected:**
- Login page appears
- Username/password fields visible
- Role selector visible

---

## 🧪 Test 1: Zero-Trust Encryption (CRITICAL)

### Purpose
Verify plaintext NEVER appears in network payload

### Steps

**1.1: Open DevTools**
- Press: F12
- Go to: Network tab
- Leave DevTools open

**1.2: Login**
- Username: `admin`
- Password: `admin123`
- Role: Admin (selected)
- Click: "Login"

**1.3: Navigate to Ingestion**
- Go to: Admin Dashboard
- Scroll to: "🔐 Secure Document Storage"

**1.4: Enter Sensitive Data**
- Paste this into textarea:
```
SENSITIVE FINANCIAL INFORMATION
================================
Credit Card: 4532-1234-5678-9010
Name: John Doe
Routing: 123456789
SSN: 123-45-6789
```

**1.5: Monitor Network**
- Keep DevTools visible
- Watch Network tab
- Do NOT clear it

**1.6: Trigger Encryption**
- Click: "🔐 Encrypt Locally & Upload"

**1.7: Enter Master Key**
- Prompt appears: "Enter Master Key"
- Paste: `Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y`
- Click: OK

**1.8: Inspect Network Request**

Immediately check POST /ingest request:

```
Network Tab → POST /ingest → Request Payload
```

**Inspection Checklist:**

```
Search for these strings in Request Payload:

❌ DO NOT FIND:
   [ ] "4532"              (Credit card)
   [ ] "1234-5678"         (Credit card)
   [ ] "123-45-6789"       (SSN)
   [ ] "123456789"         (Routing)
   [ ] "John Doe"          (Name)
   [ ] "SENSITIVE"         (Document content)

✅ SHOULD FIND:
   [ ] "encrypted_content" (field name)
   [ ] "keyword_tokens"    (field name)
   [ ] "H3b7kL..." (Base64 ciphertext)
   [ ] "a3bC5..." (Base64 HMAC tokens)
```

**Test Result:**
- If all ✅ above are found: **PASS** ✅
- If any ❌ items are found: **FAIL** ❌

---

## 🧪 Test 2: Server Rejects Plaintext

### Purpose
Verify server actively rejects any plaintext in requests

### Steps

**2.1: Open Browser Console**
- DevTools open (F12)
- Go to: Console tab

**2.2: Attempt Plaintext Ingestion**

Paste this into console:

```javascript
fetch('/ingest', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    text: "My secret credit card: 4532-1234-5678-9010",
    role: "admin",
    intent: "normal"
  })
})
.then(r => r.json())
.then(d => console.log(d))
```

Press Enter.

**2.3: Check Response**

Expected response in console:

```json
{
  "success": false,
  "message": "SECURITY ERROR: Plaintext data detected in request. Use client-side encryption. Do not send plaintext."
}
```

Also check Network tab for POST /ingest:

```
Status: 403 Forbidden
```

**Test Result:**
- If 403 returned: **PASS** ✅
- If 200 returned: **FAIL** ❌

---

## 🧪 Test 3: Required Encrypted Fields

### Purpose
Verify server requires all encrypted fields

### Steps

**3.1: Attempt Incomplete Encrypted Request**

Console:

```javascript
fetch('/ingest', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    encrypted_content: "H3b7kL9mQr2sT4uV5wX6yZ...",
    // Missing "iv" and "keyword_tokens"
    role: "admin"
  })
})
.then(r => r.json())
.then(d => console.log(d))
```

**Expected Response:**

```json
{
  "success": false,
  "message": "Missing required encrypted fields: encrypted_content, iv, keyword_tokens"
}
```

**Status:** 400 Bad Request

**Test Result:**
- If 400 returned with correct message: **PASS** ✅
- If 200 returned: **FAIL** ❌

---

## 🧪 Test 4: Search Still Works

### Purpose
Verify encrypted search still functions after zero-trust changes

### Steps

**4.1: Admin Dashboard**
- Already at: Admin Dashboard
- Scroll to: "🔑 Create Secure Access Token"

**4.2: Generate Token**
- Keyword: `john`
- Intent: `Normal`
- Click: "🔑 Generate Access Token"

**Expected:**
```
📋 Encrypted Search Token:
[Long Base64 String...]

📋 Index Token:
[Long Base64 String...]

⏱️ Expires in: 2:59
```

**4.3: Copy Tokens**
- Copy: Index Token (first field)
- Copy: Search Token (second field)

**4.4: Switch to Employee**
- Click: "🚪 Logout"
- Login as: employee / emp123

**4.5: Search**
- Go to: Employee Dashboard
- Find: "🔍 Search Using Secure Token"
- Paste: Index Token
- Paste: Search Token
- Click: "🔍 Execute Encrypted Search"

**Expected:**
```
✅ Found 1 encrypted document(s)

📄 Document 1
ID: doc_xxx
🔐 Encrypted

[Encrypted content blob...]
```

**Test Result:**
- If encrypted results appear: **PASS** ✅
- If error: **FAIL** ❌

---

## 🧪 Test 5: Optional Client Decryption

### Purpose
Verify client-side decryption works (optional feature)

### Steps

**5.1: Search Results**
- Should have results from Test 4

**5.2: Click Decrypt**
- Button: "🔓 Decrypt Locally (Client-Side)"

**5.3: Enter Master Key**
- Prompt: "Enter Master Key"
- Paste: `Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y`

**5.4: View Plaintext**

Expected:
```
✅ Decrypted Content (Client-Side):

SENSITIVE FINANCIAL INFORMATION
================================
Credit Card: 4532-1234-5678-9010
...
```

Message:
```
✅ Decrypted locally in browser. Server never saw plaintext or key.
```

**Test Result:**
- If plaintext appears in browser: **PASS** ✅
- If decryption fails: **FAIL** ❌

---

## 🧪 Test 6: Admin-Only High-Risk

### Purpose
Verify role-based access control (already implemented, should still work)

### Steps

**6.1: Employee Dashboard**
- Already logged in as: employee

**6.2: Try High-Risk**
- Go to: "🔑 Search Token Generation"
- Keyword: `card`
- Intent: `high-risk` (try to select)

**Expected:**
- High-risk option NOT available (grayed out)
- OR error message: "Access denied"

**Test Result:**
- If high-risk blocked: **PASS** ✅
- If high-risk allowed: **FAIL** ❌

---

## 🧪 Test 7: UI Messaging Clarity

### Purpose
Verify zero-trust messaging is clear to users

### Steps

**7.1: Admin Dashboard**
- Go to: Admin Dashboard
- Look at: "Secure Document Storage" section

**Check for these messages:**

```
✅ "ZERO-TRUST ENCRYPTION ENFORCED"
✅ "Plaintext stays in browser memory only"
✅ "Local encryption before upload (AES-256-GCM)"
✅ "Keywords extracted client-side"
✅ "Server receives ONLY encrypted data"
```

**7.2: Ingestion Success**
- Complete ingestion
- Look at: "Zero-Trust Encryption Confirmed" section

**Check for:**

```
✅ "Plaintext encrypted locally in browser"
✅ "Keywords extracted locally"
✅ "Encrypted keyword tokens generated locally"
✅ "Server received ONLY: encrypted_content + encrypted_tokens"
✅ "Plaintext NEVER transmitted over network"
✅ "Master key NEVER sent to server"
✅ "Server NEVER decrypts data"
```

**Test Result:**
- If all messages present: **PASS** ✅
- If missing: **FAIL** ❌

---

## ✅ Test Summary

### Test Coverage

| Test | Purpose | Status |
|------|---------|--------|
| 1 | Zero-Trust Network Payload | [ ] PASS [ ] FAIL |
| 2 | Server Rejects Plaintext | [ ] PASS [ ] FAIL |
| 3 | Requires Encrypted Fields | [ ] PASS [ ] FAIL |
| 4 | Search Still Works | [ ] PASS [ ] FAIL |
| 5 | Client Decryption Works | [ ] PASS [ ] FAIL |
| 6 | Role-Based Access | [ ] PASS [ ] FAIL |
| 7 | UI Messaging Clear | [ ] PASS [ ] FAIL |

### Overall Result

```
Total Tests: 7
Passed: [ ] / 7
Failed: [ ] / 7

Status: [ ] ALL PASS ✅  [ ] SOME FAIL ❌
```

---

## 📊 Key Observations to Document

### Network Security

**Observation 1: No Plaintext in Transit**
- Plaintext document: `"4532-1234-5678-9010"`
- Network shows: `"H3b7kL9mQr2sT4uV5wX6yZ..."`
- Conclusion: ✅ Zero-trust encryption working

**Observation 2: Server Rejects Plaintext**
- Manual request with plaintext
- Server response: 403 Forbidden
- Conclusion: ✅ Security policy enforced

**Observation 3: Search Without Decryption**
- Search uses encrypted tokens
- Server returns encrypted results
- Conclusion: ✅ Searchable encryption working

### Client-Side Verification

**Observation 4: Master Key Never Transmitted**
- Search Network tab for key base64
- Search for: `Xd7Fk9mL2pQr3sT4uV5wX6yZ...`
- Result: NOT FOUND in any request
- Conclusion: ✅ Key protection working

**Observation 5: Optional Local Decryption**
- Decryption happens in browser
- Server not involved
- Plaintext only in browser memory
- Conclusion: ✅ Client-side decryption working

---

## 🎯 Judge Presentation Script

**"Let me show you zero-trust encryption in action:"**

1. **Open DevTools**
   - "Press F12 and go to Network tab"

2. **Ingest Sensitive Data**
   - "I'll enter a credit card number: 4532-1234-5678-9010"
   - "Click encrypt"

3. **Inspect Network**
   - "Look at the POST /ingest request"
   - "Search for '4532' in the payload..."
   - "Not found! The credit card was never transmitted"

4. **Verify Server Rejects Plaintext**
   - "Let me attempt sending plaintext..."
   - "Server returns 403 Forbidden"
   - "The system actively rejects plaintext"

5. **Show Search Works**
   - "Despite no plaintext, search still works"
   - "We search using encrypted tokens"
   - "And get encrypted results"

6. **Explain Architecture**
   - "Encryption: Client-side (AES-256-GCM)"
   - "Network: Only ciphertext (Base64)"
   - "Server: Never decrypts"
   - "Result: Zero-trust architecture"

---

## ✨ Success Criteria for Judges

At the end of testing, judges should understand:

- ✅ **Search works WITHOUT decryption** on server
- ✅ **Plaintext NEVER leaves browser** (DevTools proves it)
- ✅ **Tokens are context-aware** (role + intent)
- ✅ **Tokens are time-bound** (3-minute expiry)
- ✅ **Zero-trust architecture** is real and verified
- ✅ **Production-grade security** (industry standards)

---

**When all tests pass: READY FOR JUDGES** 🎉

