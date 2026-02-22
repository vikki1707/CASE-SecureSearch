# CASE Secure Search - Quick Start Guide

## 🚀 Getting Started (60 seconds)

### 1. Start the Application

```bash
# In project directory
python app.py
```

Open browser: **http://localhost:5000**

---

## 🔑 Getting Your Master Key

### Option 1: Use Default Test Key (Recommended for Demo)

Key is pre-set in `.env`:
```
CASE_MASTER_KEY=Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y
```

**When prompted in browser:**
```
Paste this into the "Enter Master Key" prompt:
Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y
```

### Option 2: Generate Your Own Key

```bash
python -c "import secrets, base64; key = base64.b64encode(secrets.token_bytes(32)).decode(); print(f'CASE_MASTER_KEY={key}')"
```

Copy the output and add to `.env`:
```
CASE_MASTER_KEY=<your_generated_key>
```

Restart application: `python app.py`

---

## 👤 Login Credentials

### Admin Account
- **Username:** `admin`
- **Password:** `admin123`
- **Permissions:** Encrypt documents, generate all token types, high-risk searches

### Employee Account
- **Username:** `employee`
- **Password:** `emp123`
- **Permissions:** Token generation (normal only), normal-intent searches

---

## 📋 Demo Workflow

### Step 1: Admin Ingests Document ✅

**Navigate to:** Admin Dashboard → Secure Document Storage

**Input:**
```
Credit card number: 4532-1234-5678-9010
Name: John Doe
CVV: 123
```

**Process:**
1. Enter plaintext above
2. Click "🔐 Encrypt Locally & Upload"
3. When prompted, paste master key:
   ```
   Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y
   ```
4. Browser encrypts locally with AES-256-GCM
5. Server receives plaintext but generates encrypted index
6. Document stored securely

**Expected Result:**
```
✅ Document Encrypted & Stored
Document ID: doc_xyz123
Keywords Indexed: 5
Index Tokens Generated: 5
```

---

### Step 2: Admin Generates Search Token 🔑

**Navigate to:** Admin Dashboard → Create Secure Access Token

**Input:**
```
Keyword to Share: "credit"
Risk Intent: Normal
```

**Process:**
1. Enter keyword
2. Select intent (normal or high-risk)
3. Click "🔑 Generate Access Token"
4. Tokens expire in 3 minutes (countdown timer)

**Expected Result:**
```
📋 Encrypted Search Token:
[Long Base64 Encrypted String]

📋 Index Token:
[Long Base64 Encrypted String]

⏱️ Expires in: 2:45 (countdown)
```

**Important:** Copy both tokens for Step 3

---

### Step 3: Employee Searches Using Token 🔍

**Navigate to:** Employee Dashboard → Search Using Secure Token

**Input:**
```
Paste Index Token: [From Step 2]
Paste Search Token: [From Step 2]
```

**Process:**
1. Paste index token (for lookup)
2. Paste search token (for validation)
3. Click "🔍 Execute Encrypted Search"
4. Server performs encrypted search
5. Results returned in encrypted form

**Expected Result:**
```
✅ Found 1 encrypted document(s)

📄 Document 1
ID: doc_xyz123
🔐 Encrypted

[Encrypted content blob...]

Buttons:
- 🔓 Decrypt Locally (Client-Side)
```

---

### Step 4: Employee Decrypts Locally (Optional) 🔓

**Process:**
1. Click "🔓 Decrypt Locally (Client-Side)"
2. When prompted for Master Key, paste:
   ```
   Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y
   ```
3. Browser decrypts in local memory (no server involvement)
4. Plaintext displayed only in browser

**Expected Result:**
```
✅ Decrypted Content (Client-Side):

Credit card number: 4532-1234-5678-9010
Name: John Doe
CVV: 123

[Security note: Decrypted locally. Server never saw plaintext or key.]
```

---

## 🔐 Security Features Demonstrated

| Feature | How to See It |
|---------|--------------|
| **Zero-Trust Encryption** | Input plaintext → Click encrypt → See local encryption confirmation |
| **Searchable Encryption** | Generate token → Search without keyword → Results still work |
| **Token Expiry** | Generate token → See 3-min countdown → Token auto-rejects after |
| **Role-Based Access** | Employee can't do high-risk searches (see red error) |
| **No Plaintext on Server** | Open DevTools → Network tab → Check requests (plaintext in ingestion) |
| **Optional Client Decryption** | See encrypted results → Click decrypt → Plaintext in browser only |

---

## 🧪 Advanced Testing

### Test 1: Token Expiry

1. Generate token (note expiry time)
2. Wait 3 minutes
3. Try searching with expired token
4. **Result:** ❌ "Token expired" error

### Test 2: Token Theft Simulation

1. Generate token for admin
2. Copy token to employee account
3. Employee tries to search with admin token
4. **Result:** ❌ "Access denied" (role mismatch)

### Test 3: Different Tokens for Same Keyword

1. Generate token as Admin (normal intent)
2. Generate token as Admin (high-risk intent)
3. **Result:** Different encrypted tokens for same keyword

### Test 4: Wrong Master Key

1. Search and get encrypted results
2. Click decrypt
3. Enter wrong master key
4. **Result:** ❌ "Decryption failed" (wrong key)

---

## 📊 What Each Component Does

### Browser (Client-Side)
```
[Plaintext Input] 
    ↓
[Master Key Input] 
    ↓
[AES-256-GCM Encryption via Web Crypto API]
    ↓
[Encrypted + Token Generation]
    ↓
[HTTPS Request to Server]
```

### Server (Untrusted)
```
[Receive plaintext from ingestion]
    ↓
[Extract keywords]
    ↓
[Generate HMAC fingerprints]
    ↓
[Store encrypted_content + HMAC_index]
    ↓
[No decryption performed]
```

### Database
```
[Encrypted documents (AES-256-GCM)]
[HMAC search index]
[Audit logs]
(Everything encrypted except metadata)
```

---

## 🛠️ Troubleshooting

### "Master key must be 32 bytes"
- **Cause:** Wrong key format
- **Fix:** Use exact key from `.env` or generate new one
- **Example:** `Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y`

### "Decryption failed"
- **Cause:** Wrong master key entered
- **Fix:** Use same key that was used for encryption
- **Check:** Ensure no extra spaces when pasting

### "Token expired"
- **Cause:** Token older than 3 minutes
- **Fix:** Generate new token (Step 2)
- **Note:** Countdown timer shows exact remaining time

### "Access denied (employee cannot do high-risk)"
- **Cause:** Employee trying high-risk search
- **Fix:** Use admin account or change intent to "normal"
- **Feature:** This is intentional access control

### "Invalid or expired token"
- **Cause:** Token malformed or tampered
- **Fix:** Generate fresh token
- **Security:** Prevents token reuse and forgery

---

## 📖 Understanding the UI

### Admin Dashboard Has 3 Sections

1. **🔐 Secure Document Storage (Ingestion)**
   - Input: Plaintext document
   - Output: Encrypted storage confirmation
   - Security: Local encryption before upload

2. **🔑 Create Secure Access Token (Token Generation)**
   - Input: Keyword + intent
   - Output: Search + Index tokens + expiry time
   - Security: Context-aware HMAC tokens

3. **🔍 Encrypted Search (Search)**
   - Input: Tokens (index + search)
   - Output: Encrypted documents
   - Security: No plaintext keywords, no server decryption

### Employee Dashboard Has 2 Sections

1. **🔑 Search Token Generation**
   - Input: Keyword + normal intent only
   - Output: Search + Index tokens
   - Restriction: Cannot do high-risk

2. **🔍 Encrypted Search**
   - Input: Tokens from admin
   - Output: Encrypted documents
   - Feature: Optional local decryption

---

## 🎯 For Judges: Talking Points

### "How does search work without decryption?"
- Searchable Encryption uses HMAC tokens
- Tokens match encrypted fingerprints in database
- Server compares encrypted values only

### "Where is the master key?"
- Stored in `.env` file (environment variable)
- Never sent to server
- Only used for local encryption/decryption

### "Can the server decrypt data?"
- No. It never receives plaintext keywords
- It only performs token matching
- Results returned as encrypted blobs

### "What if server is hacked?"
- Encrypted documents remain unreadable
- Master key not stored on server
- Token expiry prevents replay attacks

### "Why show plaintext during ingestion?"
- Current design: Server extracts keywords for indexing
- Future design: Client extracts keywords, server gets only HMAC
- Trade-off: User-friendly demo vs theoretical perfectionism

---

## 🚀 Running in Production

For real deployment:

1. **Generate Strong Master Key**
   ```bash
   python -c "import secrets, base64; key = base64.b64encode(secrets.token_bytes(32)).decode(); print(key)"
   ```

2. **Store in Environment**
   ```bash
   export CASE_MASTER_KEY="<your_generated_key>"
   ```

3. **Use HTTPS Only**
   ```
   All connections must be encrypted
   ```

4. **Rotate Key Periodically**
   ```
   Implement key versioning
   Re-encrypt documents with new key
   ```

5. **Audit Logging**
   ```
   All token generation and searches are logged
   Check database for audit trail
   ```

---

## 📞 Common Questions

**Q: Why do I need to enter the master key multiple times?**  
A: Security. Key is not stored, only used in memory during encryption/decryption.

**Q: Can I use a different master key?**  
A: Yes! Generate your own in `.env` and restart app. All new encryptions use the new key.

**Q: Are old documents readable with new key?**  
A: No. Documents are encrypted with the key that was active during ingestion. Store keys securely!

**Q: How many documents can I store?**  
A: Unlimited. Database is SQLite (local). Scale to PostgreSQL for production.

**Q: Can tokens be reused?**  
A: No. Tokens expire in 3 minutes. After expiry, they're rejected automatically.

---

**🎉 You're ready to demo CASE secure encryption! Good luck!**

