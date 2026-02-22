# CASE API Documentation

Complete reference for all CASE API endpoints.

## Base URL

```
http://localhost:5000
```

For production:
```
https://your-domain.com
```

## Authentication

Currently no authentication required. For production, implement:
- API Key authentication
- OAuth2 / OpenID Connect
- JWT tokens
- mTLS certificates

## Response Format

All responses are JSON:

**Success Response:**
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "data": {...}
}
```

**Error Response:**
```json
{
  "success": false,
  "message": "Description of what went wrong"
}
```

## Common HTTP Status Codes

| Code | Meaning |
|------|---------|
| 200 | Success |
| 201 | Created |
| 400 | Bad Request |
| 403 | Forbidden (Access Denied) |
| 404 | Not Found |
| 500 | Internal Server Error |

---

## Endpoints

### 1. Health Check

Check if server is running.

**Endpoint:**
```
GET /health
```

**Parameters:** None

**Example Request:**
```bash
curl http://localhost:5000/health
```

**Example Response:**
```json
{
  "status": "healthy",
  "service": "CASE Secure Search Engine"
}
```

**Status Code:** 200

---

### 2. Ingest Document

Store a plaintext document encrypted.

**Endpoint:**
```
POST /ingest
```

**Request Body:**
```json
{
  "text": "string (required)",
  "id": "string (optional, auto-generated if not provided)",
  "metadata": {
    "key": "value"
  }
}
```

**Parameters:**
- `text` (string, required): The plaintext document to encrypt and store
- `id` (string, optional): Unique document identifier. Auto-generated UUID if not provided.
- `metadata` (object, optional): Custom metadata (stored with encrypted document)

**Example Request:**
```bash
curl -X POST http://localhost:5000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Confidential financial report for Q4 2025. Revenue increased 25%.",
    "id": "financial-2025-q4",
    "metadata": {
      "type": "financial",
      "quarter": "Q4",
      "year": 2025,
      "sensitivity": "high"
    }
  }'
```

**Example Response (Success):**
```json
{
  "success": true,
  "message": "Document ingested successfully",
  "result": {
    "document_id": "financial-2025-q4",
    "keywords_count": 7,
    "encrypted_length": 247,
    "keywords_sample": [
      "confidential",
      "financial",
      "report",
      "q4",
      "revenue"
    ]
  }
}
```

**Status Code:** 201

**Error Examples:**

Document already exists:
```json
{
  "success": false,
  "message": "Document financial-2025-q4 already exists"
}
```

Empty text:
```json
{
  "success": false,
  "message": "Text cannot be empty"
}
```

---

### 3. Batch Ingest Documents

Store multiple documents efficiently.

**Endpoint:**
```
POST /ingest/batch
```

**Request Body:**
```json
{
  "documents": [
    {
      "text": "string (required)",
      "id": "string (optional)",
      "metadata": {}
    },
    ...
  ]
}
```

**Example Request:**
```bash
curl -X POST http://localhost:5000/ingest/batch \
  -H "Content-Type: application/json" \
  -d '{
    "documents": [
      {
        "text": "Financial data",
        "id": "doc-1",
        "metadata": {"type": "finance"}
      },
      {
        "text": "Personnel records",
        "id": "doc-2",
        "metadata": {"type": "hr"}
      },
      {
        "text": "Research findings",
        "id": "doc-3",
        "metadata": {"type": "research"}
      }
    ]
  }'
```

**Example Response:**
```json
{
  "success": true,
  "summary": {
    "total": 3,
    "succeeded": 3,
    "failed": 0,
    "errors": []
  }
}
```

**Status Code:** 201

---

### 4. Generate Search Token

Create a context-aware, encrypted search token.

**Endpoint:**
```
POST /token/generate
```

**Request Body:**
```json
{
  "keyword": "string (required)",
  "user_role": "string (required)",
  "risk_intent": "string (optional, default: 'normal')"
}
```

**Parameters:**
- `keyword` (string, required): The search keyword (plaintext)
- `user_role` (string, required): User role for access control
  - Allowed values: `admin`, `auditor`, `employee`
- `risk_intent` (string, optional): Risk level of search
  - Allowed values: `normal`, `high-risk`
  - Default: `normal`

**Access Control Rules:**
```
admin     → normal ✅, high-risk ✅
auditor   → normal ✅, high-risk ❌
employee  → normal ✅, high-risk ❌
```

**Example Request (Admin - High Risk):**
```bash
curl -X POST http://localhost:5000/token/generate \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "suspicious_transaction",
    "user_role": "admin",
    "risk_intent": "high-risk"
  }'
```

**Example Response (Success):**
```json
{
  "success": true,
  "message": "Token valid until 2026-02-21T13:00:00",
  "search_token": "R1Z8k2m9pQ7jX4vL6nY8aB1cD3eF5gH7iK9jL2mN4oP6qR8sT0u",
  "expires_at": "2026-02-21T13:00:00",
  "note": "Use this encrypted token for searching. Never send plaintext keyword."
}
```

**Status Code:** 200

**Error Examples (Forbidden):**

Employee trying high-risk search:
```json
{
  "success": false,
  "message": "Role employee cannot perform high-risk searches"
}
```

Invalid role:
```json
{
  "success": false,
  "message": "Invalid role: hacker"
}
```

**Important Notes:**
- Tokens expire automatically after 1 hour
- Different tokens generated for same keyword if context differs
- Server never sees the plaintext keyword in searches
- Use returned token immediately (expires after 1 hour)

---

### 5. Search Documents

Perform secure search using encrypted token.

**Endpoint:**
```
POST /search
```

**Request Body:**
```json
{
  "search_token": "string (required)",
  "user_role": "string (required)",
  "risk_intent": "string (optional, default: 'normal')"
}
```

**Parameters:**
- `search_token` (string, required): Encrypted token from `/token/generate`
- `user_role` (string, required): User role (must match token generation)
- `risk_intent` (string, optional): Risk intent (must match token generation)

**Example Request:**
```bash
curl -X POST http://localhost:5000/search \
  -H "Content-Type: application/json" \
  -d '{
    "search_token": "R1Z8k2m9pQ7jX4vL6nY8aB1cD3eF5gH7iK9jL2mN4oP6qR8sT0u",
    "user_role": "admin",
    "risk_intent": "high-risk"
  }'
```

**Example Response (Success - Found):**
```json
{
  "success": true,
  "message": "Found 1 matching documents",
  "results_count": 1,
  "documents": [
    {
      "document_id": "financial-2025-q4",
      "encrypted_content": "ZKLx3pQ7jX4vL6nY8aB1cD3eF5gH7iK9jL2mN4oP6qR8sT0u+c3F5gH7i==",
      "created_at": "2026-02-21 12:30:45"
    }
  ],
  "note": "All documents are encrypted. Decrypt client-side using your master key."
}
```

**Status Code:** 200

**Example Response (Success - No Results):**
```json
{
  "success": true,
  "message": "Found 0 matching documents",
  "results_count": 0,
  "documents": []
}
```

**Error Response (Expired Token):**
```json
{
  "success": true,
  "message": "Found 0 matching documents",
  "results_count": 0,
  "documents": [],
  "note": "Token may have expired (1-hour window)"
}
```

**Client-Side Decryption:**
```python
from crypto.aes_utils import AESEncryptor, get_encryption_key_from_env

master_key = get_encryption_key_from_env()
encryptor = AESEncryptor(master_key)

# From search response
encrypted_content = response['documents'][0]['encrypted_content']
plaintext = encryptor.decrypt(encrypted_content)
print(plaintext)
```

---

### 6. Multi-Keyword Search (AND)

Search for documents matching multiple keywords (AND operation).

**Endpoint:**
```
POST /search/multi
```

**Request Body:**
```json
{
  "search_tokens": ["string", ...],
  "user_role": "string (required)",
  "risk_intent": "string (optional, default: 'normal')"
}
```

**Parameters:**
- `search_tokens` (array of strings, required): Multiple tokens from `/token/generate`
- `user_role` (string, required): User role
- `risk_intent` (string, optional): Risk intent

**Example Request:**
```bash
curl -X POST http://localhost:5000/search/multi \
  -H "Content-Type: application/json" \
  -d '{
    "search_tokens": [
      "R1Z8k2m9pQ7jX4vL6nY8aB1cD3eF5gH7iK9jL2m",
      "N4oP6qR8sT0u+c3F5gH7iK9jL2mN4oP6qR8sT0u"
    ],
    "user_role": "admin",
    "risk_intent": "normal"
  }'
```

**Example Response:**
```json
{
  "success": true,
  "message": "Found 2 documents matching all keywords",
  "results_count": 2,
  "documents": [
    {
      "document_id": "doc-001",
      "encrypted_content": "...",
      "created_at": "2026-02-21 12:30:45"
    },
    {
      "document_id": "doc-003",
      "encrypted_content": "...",
      "created_at": "2026-02-21 12:35:20"
    }
  ]
}
```

**How It Works:**
- Returns documents containing ALL keywords (AND operation)
- If searching for 2 keywords, documents must have both
- If only 1 token provided, behaves like regular search

---

### 7. Context Uniqueness Demo

Demonstrate that same keyword produces different tokens based on context.

**Endpoint:**
```
POST /token/context-demo
```

**Request Body:**
```json
{
  "keyword": "string (required)"
}
```

**Example Request:**
```bash
curl -X POST http://localhost:5000/token/context-demo \
  -H "Content-Type: application/json" \
  -d '{"keyword": "financial"}'
```

**Example Response:**
```json
{
  "success": true,
  "message": "Context-aware token generation demonstration",
  "result": {
    "keyword": "financial",
    "time_slice": "462968",
    "tokens_by_context": {
      "employee_normal": "aBC123xyz...",
      "auditor_normal": "dEF456uvw...",
      "admin_normal": "gHI789rst...",
      "admin_high-risk": "jKL012opq..."
    },
    "note": "Same keyword produces different tokens based on role, intent, and time"
  }
}
```

**Key Insight:**
Notice how the **same keyword "financial"** produces **four different tokens** based on:
1. User role (employee, auditor, admin)
2. Risk intent (normal, high-risk)
3. Time window (hourly basis)

This is the core security feature of CASE!

---

### 8. Search Audit History

Retrieve log of all search activities.

**Endpoint:**
```
GET /audit/search-history
```

**Query Parameters:**
- `limit` (integer, optional): Number of records to return. Default: 50, Max: 200

**Example Request:**
```bash
curl "http://localhost:5000/audit/search-history?limit=20"
```

**Example Response:**
```json
{
  "success": true,
  "count": 3,
  "history": [
    {
      "user_role": "admin",
      "risk_intent": "high-risk",
      "timestamp": "2026-02-21 12:45:30",
      "results_count": 1,
      "success": true
    },
    {
      "user_role": "employee",
      "risk_intent": "normal",
      "timestamp": "2026-02-21 12:44:15",
      "results_count": 0,
      "success": true
    },
    {
      "user_role": "employee",
      "risk_intent": "high-risk",
      "timestamp": "2026-02-21 12:43:00",
      "results_count": 0,
      "success": false
    }
  ]
}
```

**Audit Log Fields:**
- `user_role`: Role of user performing search
- `risk_intent`: Risk level of search
- `timestamp`: When search was performed
- `results_count`: Number of documents found
- `success`: Whether search was authorized and successful

---

## Complete Workflow Example

Here's a complete example of using all endpoints together:

```bash
#!/bin/bash

# 1. Health check
echo "=== Health Check ==="
curl http://localhost:5000/health

# 2. Ingest document
echo -e "\n=== Ingest Document ==="
INGEST=$(curl -s -X POST http://localhost:5000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Confidential financial report Q4 2025",
    "id": "doc-001",
    "metadata": {"type": "finance"}
  }')
echo $INGEST

# 3. Generate token
echo -e "\n=== Generate Token ==="
TOKEN_RESPONSE=$(curl -s -X POST http://localhost:5000/token/generate \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "financial",
    "user_role": "admin",
    "risk_intent": "normal"
  }')
echo $TOKEN_RESPONSE

TOKEN=$(echo $TOKEN_RESPONSE | grep -o '"search_token":"[^"]*"' | cut -d'"' -f4)
echo "Token: $TOKEN"

# 4. Search
echo -e "\n=== Search ==="
curl -s -X POST http://localhost:5000/search \
  -H "Content-Type: application/json" \
  -d "{
    \"search_token\": \"$TOKEN\",
    \"user_role\": \"admin\",
    \"risk_intent\": \"normal\"
  }" | jq .

# 5. Audit trail
echo -e "\n=== Audit Trail ==="
curl -s "http://localhost:5000/audit/search-history?limit=5" | jq .
```

---

## Error Handling

All errors follow a consistent format:

**Missing Required Field:**
```json
{
  "success": false,
  "message": "Missing required field: keyword"
}
```

**Invalid Role:**
```json
{
  "success": false,
  "message": "Invalid role: invalid_role"
}
```

**Access Denied:**
```json
{
  "success": false,
  "message": "Role employee cannot perform high-risk searches"
}
```

**Server Error:**
```json
{
  "success": false,
  "message": "Server error: description of error"
}
```

---

## Rate Limiting (Future)

For production:
```
/ingest, /ingest/batch: 100 requests/hour
/token/generate: 500 requests/hour
/search, /search/multi: 1000 requests/hour
/audit: 100 requests/hour
```

---

## Pagination (Future Enhancement)

```
GET /search?page=1&limit=20
GET /audit/search-history?page=2&limit=50
```

---

## Batch Operations

All batch operations return:
```json
{
  "success": true/false,
  "summary": {
    "total": 10,
    "succeeded": 9,
    "failed": 1,
    "errors": [
      {
        "document_id": "doc-x",
        "error": "Document already exists"
      }
    ]
  }
}
```

---

## Best Practices

1. **Store Tokens Temporarily**
   - Generate token when needed
   - Use immediately
   - Don't cache (expires in 1 hour)

2. **Handle Token Expiry**
   - Always check `expires_at` timestamp
   - Generate new token if searching outside window
   - Implement token refresh logic

3. **Client-Side Decryption**
   - Decrypt search results client-side only
   - Never send decrypted data to server
   - Store plaintext in memory only (encrypt at rest)

4. **Role-Based Design**
   - Use appropriate roles (don't use admin for everything)
   - Enforce principle of least privilege
   - Audit high-risk searches

5. **Error Handling**
   - Check `success` field before processing
   - Handle expired tokens gracefully
   - Log errors for debugging

---

## Security Considerations

1. Use HTTPS in production (not HTTP)
2. Validate all inputs on server
3. Implement rate limiting
4. Monitor for unusual access patterns
5. Keep audit logs for compliance
6. Rotate encryption keys periodically
7. Use strong master keys (32 bytes)
8. Implement request signing for integrity

---

## SDK/Libraries

**Python Client:**
```python
from client_example import CASEClient

client = CASEClient("http://localhost:5000")
result = client.search("token", "admin", "normal")
```

Coming soon:
- JavaScript/Node.js SDK
- Java SDK
- Go SDK

---

**Ready to build secure, searchable applications? Start with `/health` endpoint!**
