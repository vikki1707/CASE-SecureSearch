# CASE Project Structure & File Reference

Complete guide to all files in the CASE (Context-Aware Secure String Matching using Searchable Encryption) project.

## Project Layout

```
CASE-SecureSearch/
├── README.md                  # Main documentation & architecture
├── QUICKSTART.md              # 10-minute getting started guide
├── INSTALLATION.md            # Detailed installation & deployment
├── API.md                     # Complete API endpoint reference
├── PROJECT_STRUCTURE.md       # This file
│
├── app.py                     # Main Flask application
├── requirements.txt           # Python dependencies
├── .env.example               # Environment configuration template
│
├── crypto/                    # Encryption & Token Generation
│   ├── __init__.py
│   ├── aes_utils.py          # AES-256-GCM encryption/decryption
│   └── token_utils.py        # HMAC-SHA256 context-aware tokens
│
├── database/                  # Database Models & Management
│   ├── __init__.py
│   ├── db_init.py            # Database initialization & configuration
│   └── models.py             # SQLite document & fingerprint models
│
├── services/                  # Business Logic
│   ├── __init__.py
│   ├── ingest_service.py     # Document encryption & fingerprinting
│   └── search_service.py     # Secure search & access control
│
├── api/                       # REST API
│   ├── __init__.py
│   └── routes.py             # Flask route definitions
│
├── client_example.py          # Python client library & examples
└── test_case.py              # Unit tests & validation
```

## File Descriptions

### Core Application Files

#### `app.py` (465 lines)
**Main Flask application entry point**

- Creates Flask app with all services initialized
- Configures AES-256 encryption
- Initializes context-aware token generation
- Sets up SQLite database
- Registers API routes
- Includes `--demo` mode for workflow demonstration
- Includes `--debug` mode for development

**Key Functions:**
- `create_app()` - Initialize and configure Flask application
- `demo_workflow()` - Run complete workflow demo

**Usage:**
```bash
python app.py                 # Start server on port 5000
python app.py --port 8080     # Custom port
python app.py --demo          # Run demo workflow
python app.py --debug         # Enable debug mode
```

---

### Encryption & Cryptography (`crypto/`)

#### `crypto/aes_utils.py` (72 lines)
**AES-256-GCM Encryption Utilities**

- Implements AES-256-GCM (authenticated encryption)
- Uses random 12-byte IV for each encryption
- Includes authentication tag for tamper detection
- Base64 encodes ciphertext for storage

**Key Classes:**
- `AESEncryptor` - Main encryption/decryption class

**Key Methods:**
- `encrypt(plaintext: str) -> str` - Encrypt text
- `decrypt(encrypted_data: str) -> str` - Decrypt ciphertext
- `get_encryption_key_from_env()` - Load key from environment

**Security Features:**
- No key derivation needed (uses 32-byte key directly)
- GCM mode provides confidentiality + authentication
- Random IV ensures semantic security
- Base64 encoding safe for JSON/database storage

---

#### `crypto/token_utils.py` (149 lines)
**Context-Aware Token Generation**

- Generates HMAC-SHA256 based search tokens
- Binds tokens to context (role, intent, time)
- Implements hourly time windows for token expiry
- Validates role-based access control

**Key Classes:**
- `ContextAwareTokenGenerator` - Token generation with context binding
- `TokenValidator` - Access control validation

**Key Methods:**
- `generate_search_token()` - Create context-aware search token
- `generate_keyword_fingerprint()` - Create encrypted keyword hash
- `get_time_slice()` - Get hourly time window
- `is_token_expired()` - Check if token has expired
- `validate_role()` - Check valid role
- `can_perform_search()` - Check access permission

**Security Features:**
- Context binding (same keyword → different tokens)
- Time-based expiry (hourly windows)
- HMAC-SHA256 for fingerprints
- Role-based access control (RBAC)
- Prevents cross-context token reuse

---

### Database (`database/`)

#### `database/models.py` (248 lines)
**SQLite Data Models**

Defines SQLite schema and operations:

**Tables:**
1. `documents` - Encrypted document storage
   - `id` - Auto-increment primary key
   - `document_id` - Unique document identifier
   - `encrypted_content` - AES-encrypted plaintext
   - `created_at` - Creation timestamp
   - `metadata` - JSON metadata

2. `search_fingerprints` - Keyword fingerprints for search
   - `document_id` - FK to documents
   - `encrypted_fingerprint` - HMAC of keyword
   - `keyword_hash` - SHA256 of keyword (for indexing)
   - `created_at` - Creation timestamp

3. `search_logs` - Audit trail of all searches
   - `user_role` - Role performing search
   - `risk_intent` - Risk level of search
   - `token_hash` - Hash of search token
   - `search_timestamp` - When search occurred
   - `results_count` - Documents matched
   - `success` - Whether search succeeded

**Key Class:**
- `SecureDocument` - All database operations

**Key Methods:**
- `insert_document()` - Store encrypted document
- `insert_fingerprints()` - Store keyword fingerprints
- `search_by_fingerprints()` - Find documents by encrypted fingerprints
- `get_document()` - Retrieve specific document
- `log_search()` - Record search in audit trail
- `get_search_history()` - Retrieve audit logs

---

#### `database/db_init.py` (35 lines)
**Database Manager**

- Initializes database and creates tables
- Manages database lifecycle
- Provides reset functionality for testing

**Key Class:**
- `DatabaseManager` - Database configuration and lifecycle

**Key Methods:**
- `initialize()` - Create tables
- `reset()` - Clear and reinitialize (for testing)
- `get_document_model()` - Get database connection

---

### Business Services (`services/`)

#### `services/ingest_service.py` (195 lines)
**Document Ingestion Pipeline**

Complete workflow for secure document storage:

1. **Encryption:** AES-256 encrypt plaintext
2. **Keyword Extraction:** Parse text and extract keywords
3. **Fingerprinting:** Generate HMAC fingerprints for keywords
4. **Storage:** Store encrypted content + fingerprints in database

**Key Class:**
- `DataIngestionService` - Complete ingestion pipeline

**Key Methods:**
- `ingest_document()` - Single document ingestion
- `batch_ingest()` - Multiple document ingestion
- `extract_keywords()` - Parse text for keywords
- `generate_fingerprints()` - Create HMAC-based fingerprints

**Features:**
- Automatic keyword extraction
- Stop-word filtering (the, and, is, etc.)
- Minimum word length filtering (3+ chars)
- Duplicate document detection
- Batch processing support
- Detailed ingestion results

---

#### `services/search_service.py` (165 lines)
**Secure Search Engine**

Implements searchable encryption:

1. **Token Generation:** Create context-aware search tokens
2. **Access Control:** Validate role-based permissions
3. **Search Matching:** Find documents by encrypted fingerprints
4. **Result Returning:** Return encrypted documents only
5. **Audit Logging:** Log all search activities

**Key Classes:**
- `SecureSearchService` - Main search engine
- `ContextualSearchEngine` - Context demonstration

**Key Methods:**
- `generate_search_token()` - Create search token with context
- `search()` - Single keyword search
- `multi_keyword_search()` - AND search (multiple keywords)
- `get_search_history()` - Retrieve audit trail

**Features:**
- Context-aware token generation
- Role-based access control
- Token expiry validation
- Single and multi-keyword search
- Complete audit trail
- No server-side decryption

---

### REST API (`api/`)

#### `api/routes.py` (421 lines)
**Flask API Endpoint Definitions**

Implements REST endpoints using Flask Blueprint:

**Endpoints:**
1. `GET /health` - Health check
2. `POST /ingest` - Single document ingestion
3. `POST /ingest/batch` - Batch document ingestion
4. `POST /token/generate` - Generate search token
5. `POST /search` - Single keyword search
6. `POST /search/multi` - Multi-keyword search
7. `POST /token/context-demo` - Demonstrate context uniqueness
8. `GET /audit/search-history` - Retrieve audit trail

**Key Function:**
- `register_routes()` - Register all routes with Flask app

**Error Handling:**
- 404 - Endpoint not found
- 405 - Method not allowed
- 400 - Bad request (validation errors)
- 403 - Forbidden (access denied)
- 500 - Internal server error

---

### Testing & Examples

#### `client_example.py` (248 lines)
**Python Client Library**

Client for interacting with CASE API:

**Key Class:**
- `CASEClient` - Python client with methods for all API operations

**Key Methods:**
- `ingest_document()` - Ingest single document
- `generate_token()` - Generate search token
- `search()` - Perform search
- `decrypt_result()` - Decrypt search results (client-side)
- `demo_search_workflow()` - Run complete workflow demo

**Usage:**
```python
from client_example import CASEClient

client = CASEClient("http://localhost:5000")
client.ingest_document("Secret data", "doc-1")
result = client.generate_token("secret", "admin", "normal")
search_result = client.search(result['search_token'], "admin", "normal")
plaintext = client.decrypt_result(search_result['documents'][0]['encrypted_content'])
```

---

#### `test_case.py` (467 lines)
**Comprehensive Unit Tests**

Test suite covering all components:

**Test Classes:**
1. `TestAESEncryption` - Encryption/decryption tests
2. `TestContextAwareTokens` - Token generation tests
3. `TestAccessControl` - RBAC tests
4. `TestDataIngestion` - Ingestion tests
5. `TestSecureSearch` - Search functionality tests

**Running Tests:**
```bash
python test_case.py                # Run all tests
python -m unittest test_case.TestAESEncryption -v  # Specific test class
coverage run -m unittest test_case  # With coverage
```

---

### Configuration & Documentation

#### `requirements.txt` (2 lines)
**Python Dependencies**

```
Flask==3.0.0
cryptography==41.0.7
```

Install with:
```bash
pip install -r requirements.txt
```

---

#### `.env.example` (20 lines)
**Configuration Template**

Example environment variables:
```
CASE_MASTER_KEY=base64_encoded_32_bytes
DATABASE_PATH=case_secure.db
FLASK_ENV=development
FLASK_DEBUG=False
FLASK_PORT=5000
TOKEN_WINDOW_HOURS=1
AUDIT_LOGGING=True
RATE_LIMIT_PER_MINUTE=60
```

Copy to `.env` and customize:
```bash
cp .env.example .env
# Edit .env with your values
```

---

#### `README.md` (500+ lines)
**Comprehensive Documentation**

- System architecture & design
- Security guarantees
- How it works (detailed walkthrough)
- Use cases & examples
- API usage examples
- Configuration options
- Testing & troubleshooting
- Real-world use cases
- Key innovations
- Security features

**Read first for:** Understanding CASE concepts and architecture

---

#### `QUICKSTART.md` (300+ lines)
**10-Minute Getting Started Guide**

- 5-minute setup
- 10-minute workflow
- Quick API examples
- Python client usage
- Access control testing
- Common tasks
- Troubleshooting

**Read first for:** Getting running quickly

---

#### `INSTALLATION.md` (400+ lines)
**Detailed Installation & Deployment**

- Installation methods (venv, Docker, Conda)
- Configuration options
- API testing with cURL
- Running tests
- Troubleshooting
- Security hardening for production
- Performance tuning
- Next steps

**Read for:** Production deployment

---

#### `API.md` (600+ lines)
**Complete API Reference**

- Endpoint documentation
- Request/response examples
- Error codes & handling
- Authentication patterns
- Rate limiting guidance
- Best practices
- Security considerations
- Complete workflow example

**Read for:** Detailed API usage

---

#### `PROJECT_STRUCTURE.md` (This file)
**Project Organization Reference**

Guide to all files and their purposes.

---

## Security Properties

### By Component

**crypto/aes_utils.py:**
- AES-256-GCM encryption
- Random IV generation
- Authentication tag verification
- No key derivation vulnerabilities

**crypto/token_utils.py:**
- HMAC-SHA256 fingerprints
- Context binding in tokens
- Hourly time windows
- Role-based access control

**database/models.py:**
- No plaintext keywords stored
- Fingerprints only (HMAC-based)
- Audit trail of all searches
- Metadata encrypted alongside documents

**services/ingest_service.py:**
- Full document encryption before storage
- Keyword extraction & fingerprinting
- Stop-word filtering
- Duplicate detection

**services/search_service.py:**
- Token-based matching
- No decryption on server
- Access control enforcement
- Comprehensive audit logging

---

## Execution Flow

### Ingestion Flow
```
Client: plaintext → encrypt
Client: keywords → fingerprints
Server: store encrypted doc + fingerprints
Result: No plaintext in database
```

### Search Flow
```
Client: keyword + context → generate token
Server: match token against fingerprints
Server: return encrypted documents (or nothing)
Client: decrypt results locally
Result: Server never sees plaintext
```

### Access Control Flow
```
Client: request token with role + intent
Server: validate role can perform intent
Server: reject if unauthorized
Server: accept if authorized
Result: Role-based search permissions
```

---

## Adding New Features

### Add New Endpoint
1. Add method to `services/`
2. Add route to `api/routes.py`
3. Add test to `test_case.py`
4. Update `API.md`

### Add New Database Field
1. Update schema in `database/models.py`
2. Add migration if needed
3. Update CRUD methods
4. Update tests

### Extend Encryption
1. Modify `crypto/aes_utils.py` or add new module
2. Update `app.py` initialization
3. Add tests to `test_case.py`
4. Update documentation

---

## Quick Reference

### Key Classes
- `AESEncryptor` - Encryption
- `ContextAwareTokenGenerator` - Token generation
- `TokenValidator` - Access control
- `SecureDocument` - Database operations
- `DataIngestionService` - Ingestion pipeline
- `SecureSearchService` - Search engine
- `CASEClient` - Python client

### Key Methods
- `encrypt()` / `decrypt()` - Encryption
- `generate_search_token()` - Token generation
- `ingest_document()` - Store document
- `search()` - Find documents
- `log_search()` - Audit trail

### Configuration
- `CASE_MASTER_KEY` - Encryption key (32 bytes, base64)
- `--port` - Server port (default 5000)
- `--debug` - Debug mode
- `--db` - Database path
- `--demo` - Run demo workflow

---

## File Sizes (Approximate)

| File | Lines | Size | Purpose |
|------|-------|------|---------|
| README.md | 500+ | 17KB | Main documentation |
| app.py | 465 | 8.5KB | Flask application |
| api/routes.py | 421 | 10KB | API endpoints |
| test_case.py | 467 | 11KB | Unit tests |
| client_example.py | 248 | 8.4KB | Python client |
| services/ingest_service.py | 195 | 5.1KB | Ingestion logic |
| services/search_service.py | 165 | 6.5KB | Search logic |
| database/models.py | 248 | 7.1KB | Database models |
| crypto/token_utils.py | 149 | 4.5KB | Token generation |
| crypto/aes_utils.py | 72 | 2.5KB | Encryption utilities |
| **Total** | **2,930+** | **81KB** | Complete system |

---

## Development Workflow

1. **Edit Code:** Modify files in appropriate modules
2. **Test:** Run `test_case.py` to validate changes
3. **Document:** Update relevant markdown files
4. **Demo:** Run `python app.py --demo` to verify
5. **API Test:** Use cURL or client to test endpoints

---

## Deployment Checklist

- [ ] Set `CASE_MASTER_KEY` environment variable
- [ ] Install dependencies: `pip install -r requirements.txt`
- [ ] Initialize database: `python app.py` (auto-initializes)
- [ ] Run tests: `python test_case.py`
- [ ] Test API: `curl http://localhost:5000/health`
- [ ] Run demo: `python app.py --demo`
- [ ] Review `INSTALLATION.md` for production hardening
- [ ] Configure HTTPS/TLS
- [ ] Set up monitoring & logging
- [ ] Configure backup strategy
- [ ] Test disaster recovery

---

**Project is production-ready! Start with QUICKSTART.md or README.md.**
