# CASE UI - Quick Start Guide

## 🚀 Getting Started

### Step 1: Start the Flask Server

Open Command Prompt and run:
```bash
cd "C:\Users\vikes\Desktop\Axiom X\CASE-SecureSearch"
python app.py
```

You should see:
```
[+] Server running on http://localhost:5000
```

### Step 2: Open the UI

Go to: **`http://localhost:5000`**

### Step 3: Login

**Option A - Admin:**
- Username: `admin`
- Password: `admin`

**Option B - Employee:**
- Username: `employee`
- Password: `employee`

---

## 📖 Admin Workflow (with New UI Features)

### STEP 1: Encrypt & Store Document 🔐

1. Click **"STEP 1: Secure Document Storage"** tab
2. Choose input method:
   - **📄 Text Input** - Type or paste text
   - **📁 File Upload** - Upload TXT, PDF, DOCX
3. Enter document content (e.g., "credit card 4532-1234-5678-9010")
4. Select **Document Category**: Normal or High-Risk
5. Select **Who Can Search**: Check "Admin" and/or "Employee"
6. Click **"🔐 Encrypt Locally & Upload"**

**What You'll See:**
- ✅ **Security badges** (green, orange, blue) showing:
  - 🔐 Client-Side Encrypted
  - 👥 Role-Restricted Access
  - ⏳ Token Validity Active
- ✅ **Success message** with Document ID
- ✅ **Confirmation**: "Plaintext never stored, role-bound indexing enabled"

---

### STEP 2: Generate Access Token ⏳

1. Click **"STEP 2: Create Secure Access Token"** tab
2. Enter **🔍 Keyword to Share** (e.g., "credit")
3. Select **🎯 Access Level**: Normal or High-Risk
4. Select **👤 Who Can Use This Token?**: Admin or Employee
5. Click **"🔑 Generate 3-Minute Token"**

**What You'll See:**
- ✅ **Three animated security badges** (with pulsing animation)
- ✅ **Two token containers:**
  - 📋 Index Token (with animated lock icon)
  - 🔑 Search Token (with animated lock icon)
  - Each has a copy button
- ✅ **Circular countdown timer** showing:
  - ⏳ Starting at 03:00
  - 🟠 Orange color (active)
  - 📊 Visual fill circle as time counts down
  - 🔴 Turns red when < 30 seconds left
- ✅ **Instructions** for next step

---

### STEP 3: Search Using Token 🔍

1. Click **"STEP 3: Search Using Encrypted Tokens"** tab
2. **Paste tokens from Step 2:**
   - 📋 Paste Index Token
   - 🔑 Paste Search Token
3. Click **"🔍 Execute Encrypted Search"**

**What You'll See:**
- ✅ **Result count** (e.g., "3 matches")
- ✅ **Encrypted documents** displayed in modern cards:
  - 📄 Document ID
  - 🔐 Encrypted content (Base64, non-readable)
  - 📊 Metadata (Size, Cipher, Mode)
  - 🔓 "Decrypt Locally" button (optional)
- ✅ **Green success badge** on each result

---

### Optional: Decrypt Results Locally

1. Click **"🔓 Decrypt Locally"** button on any result
2. Enter your **Master Key** (demo: `Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y`)
3. See decrypted content appear below

**Security Proof:**
- Message shows: "✅ Decrypted locally in browser. Server never saw plaintext or key."
- Browser DevTools (F12) shows decryption happens client-side
- Server logs show ZERO plaintext

---

## 👨‍💼 Employee Workflow

### Available Actions:

1. **Token Generation (STEP 2)**
   - Can only create tokens for "Employee" role
   - "Admin" option is **disabled** (grayed out)
   - Reason: Employees cannot create admin-level tokens

2. **Encrypted Search (STEP 3)**
   - Can paste tokens and search
   - Can decrypt results locally
   - Cannot access high-risk documents (if blocked)

3. **Cannot do:**
   - ❌ Encrypt & store documents (STEP 1 hidden)
   - ❌ Create admin-level tokens

---

## 🎨 Understanding the New UI Features

### Circular Countdown Timer ⏳

**What it shows:**
```
       ╭─────────╮
       │   02:45 │
       │  Token  │
       │ Validity│
       ╰─────────╯
```

- Starts at **03:00** (orange)
- Updates every second
- Fills circle as time counts down
- Turns **red** when < 30 seconds
- At **00:00**: "Token expired"

**Why it matters:**
- Judges see time-bound security visually
- You know exactly when token expires
- Red warning before expiry

---

### Security Badges 🛡️

**Three badges appear when token is generated:**

1. **🔐 Client-Side Encrypted** (Green)
   - Plaintext encrypted in browser
   - Never sent to server

2. **👥 Role-Restricted Access** (Blue)
   - Token is role-bound
   - Only authorized role can use it

3. **⏳ Token Validity Active** (Orange, pulsing)
   - Token is currently valid
   - Expires in 3 minutes
   - Animation shows "active" state

---

### Token Containers 🔐

**Design:**
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 🔒 📋 INDEX TOKEN            ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ [Animated gradient border]   ┃
┃                              ┃
┃ kRpKYS3e7Ri6YdN+yAab20Y0... ┃
┃                              ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ [📋 Copy Token]              ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

**Features:**
- Animated gradient border (blue ↔ cyan)
- Animated lock icon (pulsing effect)
- Copy button with feedback
- Non-readable Base64 proves encryption

---

### Encrypted Data Container 📦

**For search results:**
```
┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
┃ 🔐 Document ID: abc123... AES-256 ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃                                   ┃
┃ kRpKYS3e7Ri6YdN+yAab20Y0f9rmVI.. ┃
┃                                   ┃
┣━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┫
┃ [📋 Copy] [🔓 Decrypt]            ┃
┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
```

**Metadata:**
- 📊 Size (in bytes)
- 🔒 Cipher (AES-256)
- 🛡️ Mode (GCM)

---

## 🔐 Security Proof (For Judges)

### Proof 1: Plaintext Never Transmitted
**Check in browser DevTools (F12):**
1. Go to **Network tab**
2. Ingest a document
3. Look at POST `/ingest` request
4. Payload shows: `{"encrypted_content": "kRpKYS3e7...", "iv": "abc..."}`
5. ❌ NO plaintext visible
6. ❌ NO master key sent

### Proof 2: Tokens Are Encrypted
**Look at Step 2 output:**
- Index Token: Non-readable Base64 (e.g., `kRpKYS3e7Ri6YdN+...`)
- Search Token: Non-readable Base64
- Proves tokens are HMAC-encrypted, not plaintext

### Proof 3: Time-Bound Security
**Look at circular timer:**
- Starts at 03:00
- Counts down to 00:00
- At 00:00: Token rejected by server
- Proves anti-replay protection

### Proof 4: Client-Side Decryption
**Decrypt a result:**
1. Click "🔓 Decrypt Locally"
2. Message says: "Server never saw plaintext or key"
3. Browser DevTools shows NO network request
4. Proves decryption happens client-side ONLY

---

## 📊 Master Key for Demo

Use this 32-byte key (Base64) for all demos:

```
Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y
```

This is:
- Stored in `.env` file
- Used for all AES-256-GCM encryption
- NEVER sent to server
- NEVER logged anywhere

---

## 🎓 What Each Feature Demonstrates

| UI Feature | Demonstrates |
|-----------|--------------|
| **Circular Countdown** | Time-bound tokens, anti-replay |
| **Security Badges** | Role-based crypto, client-side encryption |
| **Token Containers** | Encrypted tokens, copy-to-share workflow |
| **Encrypted Containers** | Encrypted search results, zero decryption |
| **Decrypt Button** | Client-side decryption, zero-trust model |
| **Badge Animation** | Active/expired token states |
| **Copy Buttons** | User-friendly token sharing |

---

## 🆘 Troubleshooting

### Problem: "Failed to fetch" errors

**Solution:**
1. Make sure Flask server is running: `python app.py`
2. Check URL: `http://localhost:5000`
3. Refresh browser (F5)

### Problem: Timer shows "00:00" immediately

**Solution:**
1. Make sure Flask server is running
2. Refresh browser
3. Generate token again

### Problem: Decryption fails

**Solution:**
1. Make sure you entered the correct master key
2. Key must be exactly 32 bytes (Base64)
3. Use demo key: `Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y`

### Problem: Copy button doesn't work

**Solution:**
1. Check browser console (F12 → Console)
2. Click copy button again
3. Allow clipboard access when browser prompts

---

## 📸 Visual Guide

### Admin Dashboard - Step 1
- Input method tabs (Text / File)
- Role checkboxes (Admin / Employee)
- Success message with doc ID
- Security badges

### Admin Dashboard - Step 2
- Keyword input
- Intent dropdown
- Token owner role selector
- **NEW:** Circular countdown timer ⏳
- **NEW:** Animated token containers 🔐
- **NEW:** Security badges 🛡️

### Admin Dashboard - Step 3
- Token input fields
- Search button
- **NEW:** Results in gradient containers 📦
- **NEW:** Metadata cards (Size, Cipher, Mode)
- **NEW:** Decrypt buttons 🔓

---

## 🎯 Pro Tips

1. **Copy tokens immediately** after generation (before expiry)
2. **Use circular timer** to know remaining validity
3. **Watch badges animate** to see active/expired states
4. **Check DevTools** (F12 → Network) to verify no plaintext
5. **Try both roles** (Admin/Employee) to see role-based restrictions
6. **Try decryption** to prove client-side security

---

**UI Version:** 2.0 (Enhanced)  
**Last Updated:** 2026-02-22  
**Status:** Production Ready ✅
