# 🚀 CASE UI - Quick Start (30 Seconds)

## Step 1: Set Master Key
```bash
# Windows CMD:
set MASTER_KEY=your_32_byte_encryption_key_here

# Windows PowerShell:
$env:MASTER_KEY = "your_32_byte_encryption_key_here"

# Linux/Mac:
export MASTER_KEY="your_32_byte_encryption_key_here"
```

**⚠️ Key must be exactly 32 bytes (256 bits) for AES-256**
Example: `abcdefghijklmnopqrstuvwxyz123456` (32 chars = 32 bytes)

## Step 2: Run Server
```bash
python app.py
```

You should see:
```
============================================================
CASE - Context-Aware Secure String Matching
============================================================
[*] Loading encryption key...
[+] Master key loaded (32 bytes for AES-256)
[*] Initializing AES-256 encryptor...
[+] AES-256 encryptor ready
...
[+] API routes registered

============================================================
CASE Server Ready!
============================================================
API Endpoints:
  POST /ingest
  POST /token/generate
  POST /search
  ...
UI Pages:
  /            - Login
  /admin/dashboard
  /employee/dashboard
============================================================
```

## Step 3: Open Browser
Go to: **http://localhost:5000**

## Step 4: Login

### Administrator
- Username: `admin`
- Password: `admin123`
- Access: Everything

### Employee
- Username: `employee`
- Password: `emp123`
- Access: Normal searches only

## Step 5: Try It Out

### As Admin:
1. Go to **Ingest Document** tab
2. Paste some text
3. Click **Encrypt & Store**
4. Go to **Search** tab
5. Enter a keyword from your text
6. Click **Generate Search Token**
7. Click **Search** → See encrypted results
8. Go to **Security Demo** → See how same keyword creates different tokens for different roles

### As Employee:
1. Login as employee / emp123
2. Try to search (works for normal intent)
3. Notice high-risk searches are disabled
4. Click **Permissions** tab to see why

## 🎨 Features

✅ **Dark/Light Mode** - Toggle in navbar  
✅ **Responsive Design** - Works on mobile  
✅ **Encrypted Tokens** - Role + intent + time bound  
✅ **Audit Logs** - All searches tracked  
✅ **Security Demos** - See context-aware encryption in action  
✅ **Role-Based Access** - Cryptographically enforced  

## 📝 Example Workflow

```
ADMIN INGEST:
1. Paste text: "The secret password is CASE2025"
2. System extracts keywords: ["secret", "password", "case"]
3. Encrypts document with AES-256
4. Generates fingerprints: HMAC(secret, admin, normal), etc.

ADMIN SEARCH (same hour):
1. Search for "secret"
2. Generate token: HMAC("secret", "admin", "normal", "2025-02-21 12:00")
3. Server finds matching fingerprints
4. Returns encrypted document
5. You see ciphertext (never plaintext on server)

ADMIN SEARCH DIFFERENT HOUR:
1. Same keyword "secret"
2. Different time → HMAC gives DIFFERENT token
3. Prevents replay attacks

EMPLOYEE TRIES HIGH-RISK:
1. Role is "employee"
2. Even if they send high-risk token
3. Server validates: token bound to "employee" role
4. Token invalid for high-risk context
5. Search rejected with 403 Forbidden
```

## 🔒 Security Proof Points

1. **Server Never Sees Plaintext**
   - Type "secret" → System generates HMAC token
   - Only token sent to server (not "secret")
   - Server can't decrypt HMAC back to "secret"

2. **Context Binding Works**
   - Same keyword → Different tokens for different roles
   - Go to Security Demo → Generate tokens
   - admin token ≠ employee token (same keyword)

3. **Token Theft = Useless**
   - Steal admin token
   - Try to use as employee
   - Server rejects (role mismatch in HMAC)
   - Security preserved

4. **Time Binding Works**
   - Token valid for 1 hour
   - After 1 hour, token expires
   - Must generate new token
   - Prevents unlimited token replay

## ⚙️ Default Settings

| Setting | Value |
|---------|-------|
| Port | 5000 |
| Database | case_secure.db |
| Token Expiry | 1 hour |
| AES Mode | AES-256-GCM |
| Hash Algorithm | HMAC-SHA256 |
| Time Window | 1-hour sliding |

## 🧪 Quick Tests

### Test 1: Verify Search Works
```
1. Ingest: "hello world test"
2. Search for: "hello"
3. You should see 1 result
```

### Test 2: Verify Encryption
```
1. Ingest: "my secret data"
2. Go to Search Results
3. You'll see ciphertext like: "rUeJ3xQ=="
4. NOT plaintext
```

### Test 3: Verify Role Restriction
```
As Employee:
1. Notice "High-Risk" dropdown is disabled
2. Can only select "Normal"
3. Try to search → Works
As Admin:
1. Can select both "Normal" and "High-Risk"
2. Can ingest documents
3. Can see everything
```

### Test 4: Verify Audit Log
```
1. Do 3 searches as admin
2. Go to Audit Log tab
3. See all 3 entries with:
   - Timestamp
   - Role
   - Intent
   - Keyword
   - Results
   - Status
```

## 📊 System Architecture (What's Happening)

```
┌─────────────────────────────────────────────────────────┐
│                    BROWSER (Client)                     │
│  ┌──────────────────────────────────────────────────┐   │
│  │  1. You type keyword: "secret"                   │   │
│  │  2. System generates HMAC token locally         │   │
│  │  3. Token sent to server (not "secret")          │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                          ↓
                    [HTTPS/HTTP]
                          ↓
┌─────────────────────────────────────────────────────────┐
│                   SERVER (CASE Backend)                 │
│  ┌──────────────────────────────────────────────────┐   │
│  │  1. Receive token (can't decrypt back to secret) │   │
│  │  2. Search encrypted index                       │   │
│  │  3. Match token against stored fingerprints      │   │
│  │  4. Return encrypted documents                   │   │
│  │  5. Log to audit trail (no plaintext)           │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                          ↓
                    [Encrypted Results]
                          ↓
┌─────────────────────────────────────────────────────────┐
│                   BROWSER (Client)                      │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Decrypt results locally (never on server)       │   │
│  │  Display results to you                          │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

## 🎓 What You're Learning

This demo teaches:

1. **Searchable Encryption (SSE)** - How to search encrypted data without decryption
2. **Context-Aware Security** - How to bind tokens to user context
3. **Zero-Trust Server** - Server never sees plaintext or keys
4. **Cryptographic Access Control** - Role enforcement at HMAC level
5. **Time-Bound Tokens** - Preventing replay attacks
6. **Audit Logging** - Secure logging without plaintext

---

## ❓ Common Questions

**Q: Why does my search return 0 results?**  
A: Did you ingest a document first? The index is empty on startup.

**Q: Can I change the password?**  
A: Edit app.py, find the `/login` route, change the `users` dict.

**Q: How long does a token last?**  
A: 1 hour. After that, generate a new token.

**Q: Can I see the plaintext on the server?**  
A: No. Server stores and processes only ciphertexts and tokens.

**Q: What if I steal a token?**  
A: It only works for that role + intent + time. After 1 hour it expires. If you try a different role, server rejects it.

**Q: Is this production-ready?**  
A: This is a demo. For production: add HTTPS, secure sessions, proper key management, rate limiting.

---

**Ready? → Run `python app.py` and visit http://localhost:5000** 🚀
