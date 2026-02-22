# CASE Demo: Token-Based Secure Information Sharing

## Overview
This demo demonstrates **real-world secure information sharing** using searchable encryption. Instead of sharing entire encrypted documents, admins generate time-limited tokens that grant temporary encrypted search access without exposing keywords or decryption keys.

## The Use-Case
**Scenario:** A bank stores encrypted customer records. An admin needs to temporarily share access to specific information (e.g., "account_number") with an auditor for compliance checking, but:
- The auditor should NOT see the plaintext keyword
- The auditor should NOT see other customer data
- The token should expire automatically (3 minutes)
- The server should never decrypt data

## How CASE Solves This

### Phase 1: Document Ingestion (Admin Only)
1. **Login as Admin** (username: `admin`, password: `admin123`)
2. Enter plaintext document: *"Customer John has account_number 12345 and email john@example.com"*
3. Click "Encrypt & Store Document"
4. **What happens:**
   - Document is encrypted with AES-256-GCM
   - Keywords are extracted: `customer`, `john`, `account_number`, `email`
   - Each keyword's HMAC fingerprint is computed and stored
   - **Plaintext is NEVER stored on server**

**Expected Output:**
```
✅ Document Encrypted & Stored
Document ID: doc_xxxxx
Keywords Indexed: 4
Index Tokens Generated: 4
```

### Phase 2: Generate Time-Limited Access Token
1. **Still logged in as Admin**
2. In "Create Secure Access Token" section:
   - Keyword to Share: `account_number`
   - Access Level: `normal` or `high-risk`
3. Click "Generate 3-Minute Token"
4. **What happens:**
   - Token is generated: `HMAC(master_key, "account_number" + "admin" + "normal" + time_slice)`
   - Token is valid for exactly 3 minutes
   - Countdown timer displays remaining time
   - **Only the encrypted token is displayed, never the plaintext keyword**

**Expected Output:**
```
✅ Access Token Created
Encrypted Token: af3f2d1e8b7c9a4f5e2d1b8c7a9f3e2d1b...
⏱️ Expiry Countdown: 03:00
```

### Phase 3: Search Using Token (No Keyword Input)
1. **Still in Admin dashboard OR share the token with Employee**
2. Click "Execute Encrypted Search" button
3. **What happens:**
   - Search token is sent to server
   - Server validates token hasn't expired (< 3 minutes)
   - Server validates token's role binding (admin)
   - Server matches token against encrypted index
   - **Only encrypted documents are returned**

**Expected Output:**
```
✅ Found 1 encrypted document(s) containing your shared keyword
📄 Document 1
ID: doc_xxxxx
🔐 Encrypted Content: af3f2d1e8b7c9a4f5e2d1b8c7a9f3e2d1b...
```

---

## Employee Workflow (Limited Access)

### Step 1: Generate Normal-Intent Token Only
1. **Login as Employee** (username: `employee`, password: `emp123`)
2. Can only generate **normal-intent** tokens
3. Cannot generate **high-risk** tokens
4. Same 3-minute expiry applies

**Why:** Access control is cryptographically enforced through HMAC:
- Token: `HMAC(master_key, "keyword" + "employee" + "normal" + time_slice)`
- If employee tries high-risk, server rejects it

### Step 2: Search with Token
1. Same as admin workflow
2. Returns encrypted results only

---

## Testing the Security Guarantees

### Test 1: Token Expiry
1. Generate a token
2. Wait 3 minutes
3. Try to search with expired token
4. **Expected:** ❌ Token expired error

### Test 2: Role Binding
1. **As Employee:** Generate a token with "normal" intent
2. **Try to forge high-risk:** Manually modify token in browser console
3. **Expected:** ❌ Access denied (server rejects it)

### Test 3: No Plaintext Exposure
1. Network traffic capture:
   - Ingestion request: Only encrypted content sent
   - Token generation request: Only keyword and role sent (still plaintext on client)
   - Search request: Only encrypted tokens sent
   - **No plaintext keywords in any server response**

### Test 4: Search Without Decryption
1. Perform a search
2. Check response: All documents are encrypted blobs
3. **No decryption happens on server**

---

## Key Security Properties

| Property | How It Works | Demo Evidence |
|----------|-------------|----------------|
| **No Plaintext Storage** | AES-256-GCM encryption | Ingest document → encrypted field in database |
| **No Plaintext Keywords** | HMAC tokens only | Token generation → encrypted token displayed |
| **Token Expiry** | 3-minute countdown | Token expires automatically after 180 seconds |
| **Role Binding** | Token includes role in HMAC | Employee cannot generate high-risk tokens |
| **Intent Binding** | Token includes intent in HMAC | Same keyword + different intent = different token |
| **Server Never Decrypts** | Encrypted search only | Search results are encrypted blobs |

---

## Cryptographic Details

### Token Generation
```
index_token = HMAC-SHA256(master_key, keyword + user_role + risk_intent)
search_token = HMAC-SHA256(master_key, keyword + user_role + risk_intent + timestamp_slice)
```

### Ingestion
```
For each keyword:
  fingerprint = HMAC-SHA256(master_key, keyword + user_role + intent)
  Store in encrypted_index: {fingerprint → document_id}
```

### Search
```
1. Client: Generate search_token from keyword + role + intent + time
2. Client: Send search_token to server (no plaintext keyword)
3. Server: Lookup search_token in encrypted_index
4. Server: Return matching encrypted_documents
5. Client: (Optional) Decrypt results with client's decryption key
```

---

## Demo Script (Complete Flow)

```bash
# Step 1: Start Flask server
python app.py

# Step 2: Open browser
# Navigate to http://localhost:5000

# Step 3: Login as Admin
# Username: admin
# Password: admin123
# Role: Admin

# Step 4: Ingest Document
# Document: "John Smith has SSN 123-45-6789 and email john@example.com"
# Category: normal
# Submit → See encryption success message

# Step 5: Generate Token
# Keyword: "SSN"
# Access Level: normal
# Submit → See 3-minute countdown timer

# Step 6: Search with Token
# Click "Execute Encrypted Search"
# See encrypted results

# Step 7: Test Token Expiry
# Wait 3+ minutes
# Try searching again → "Token expired" error

# Step 8: Login as Employee
# Logout, then login as employee
# employee / emp123
# 
# Can generate normal tokens: ✅
# Cannot generate high-risk tokens: ❌
# Can search with tokens: ✅
```

---

## API Endpoints (Backend)

```
POST /ingest
  - Encrypt and store plaintext document
  - Extract keywords and generate index tokens
  - Response: {doc_id, keywords_count, fingerprints_count}

POST /token/generate
  - Generate context-aware search token
  - Validate role and intent
  - Response: {search_token, index_token, expires_at}

POST /search
  - Execute encrypted search using token
  - Check token expiry and role binding
  - Response: {documents[], results_count}

GET /audit/search-history
  - View encrypted audit log
  - No plaintext leakage
```

---

## Key Insights

1. **Selective Information Sharing**
   - Instead of "share entire document", you say "here's access to keyword X"
   - Only that keyword triggers matches

2. **Temporary Access Control**
   - 3-minute token expiry means revocation is automatic
   - No need to manage long-lived API keys

3. **Cryptographic Enforcement**
   - Role and intent are embedded in HMAC
   - Cannot be forged without master key
   - Server validates on every request

4. **Zero-Trust Architecture**
   - Server never sees plaintext
   - Server never decrypts
   - Results always encrypted
   - Even if server is compromised, plaintext is safe

---

## Real-World Applications

1. **Healthcare (HIPAA)**
   - Patients share encrypted medical records with doctors temporarily
   - Token-based access instead of permanent shares

2. **Finance (GDPR)**
   - Banks share customer data with auditors for limited time
   - Automatic access revocation after audit period

3. **Enterprise (SOX)**
   - Executives share encrypted reports with compliance teams
   - Temporary access tokens instead of shared passwords

4. **Cloud Storage**
   - Users share encrypted files with time-limited tokens
   - Recipients cannot access after token expires

---

## Next Steps

1. Run the Flask app: `python app.py`
2. Test the complete workflow (Steps 1-3 above)
3. Verify security by checking network traffic
4. Explore token expiry by waiting 3+ minutes
5. Test role restrictions (employee vs admin)

**Judge Demo Points:**
- ✅ Encryption happens at ingestion (no plaintext stored)
- ✅ Search happens on encrypted data (no decryption on server)
- ✅ Tokens are time-limited (3-minute countdown)
- ✅ Tokens are role-bound (employee restricted)
- ✅ Results stay encrypted (only encrypted blobs returned)

