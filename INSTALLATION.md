# CASE Installation & Deployment Guide

## Prerequisites

- **Python 3.8+** (3.10+ recommended)
- **pip** (Python package manager)
- **SQLite3** (included with Python)

## Quick Start (5 minutes)

### 1. Install Python Dependencies

```bash
cd CASE-SecureSearch
pip install -r requirements.txt
```

This installs:
- `Flask` (3.0.0) - Web framework
- `cryptography` (41.0.7) - Cryptographic primitives

### 2. Generate Master Encryption Key

```bash
python3 -c "
import secrets
import base64
key = secrets.token_bytes(32)
print('CASE_MASTER_KEY=' + base64.b64encode(key).decode())
"
```

Save the output. You'll use it in the next step.

### 3. Set Environment Variable

**On Linux/macOS:**
```bash
export CASE_MASTER_KEY="your_key_from_step_2"
```

**On Windows (CMD):**
```cmd
set CASE_MASTER_KEY=your_key_from_step_2
```

**On Windows (PowerShell):**
```powershell
$env:CASE_MASTER_KEY = "your_key_from_step_2"
```

Or create a `.env` file:
```
CASE_MASTER_KEY=your_key_from_step_2
```

### 4. Run the Server

```bash
python app.py --port 5000
```

You should see:
```
============================================================
CASE - Context-Aware Secure String Matching
============================================================
[+] Master key loaded (32 bytes for AES-256)
[+] AES-256 encryptor ready
[+] Token generator ready
[+] Database initialized: case_secure.db

============================================================
CASE Server Ready!
============================================================

API Endpoints:
  POST /ingest                 - Ingest plaintext document
  POST /ingest/batch           - Batch ingest documents
  ...
```

### 5. Test with Demo

In another terminal:
```bash
python app.py --demo
```

This runs a complete workflow demonstrating:
- Document ingestion
- Token generation
- Secure search
- Access control
- Audit logging

## Detailed Setup

### Installation Methods

#### Method 1: Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate it
# On Linux/macOS:
source venv/bin/activate
# On Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run
python app.py --demo
```

#### Method 2: Docker

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

ENV CASE_MASTER_KEY="your_key_here"
EXPOSE 5000

CMD ["python", "app.py"]
```

Build and run:
```bash
docker build -t case-search .
docker run -e CASE_MASTER_KEY="your_key" -p 5000:5000 case-search
```

#### Method 3: Anaconda

```bash
conda create -n case python=3.10
conda activate case
pip install -r requirements.txt
python app.py
```

### Configuration Options

```bash
# Run on custom port
python app.py --port 8080

# Enable debug mode
python app.py --debug

# Use custom database
python app.py --db /path/to/custom.db

# Run demo
python app.py --demo

# All options
python app.py --port 5000 --debug --db case.db
```

## API Testing

### Using cURL

#### Health Check
```bash
curl http://localhost:5000/health
```

#### Ingest Document
```bash
curl -X POST http://localhost:5000/ingest \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Confidential financial report",
    "id": "doc-001",
    "metadata": {"type": "finance"}
  }'
```

#### Generate Token
```bash
curl -X POST http://localhost:5000/token/generate \
  -H "Content-Type: application/json" \
  -d '{
    "keyword": "financial",
    "user_role": "admin",
    "risk_intent": "normal"
  }'
```

#### Search
```bash
curl -X POST http://localhost:5000/search \
  -H "Content-Type: application/json" \
  -d '{
    "search_token": "TOKEN_FROM_ABOVE",
    "user_role": "admin",
    "risk_intent": "normal"
  }'
```

### Using Python Client

```python
from client_example import CASEClient

client = CASEClient("http://localhost:5000")

# Ingest
client.ingest_document("Secret data", "doc-1")

# Generate token
result = client.generate_token("secret", "admin", "normal")
token = result['search_token']

# Search
search_result = client.search(token, "admin", "normal")

# Decrypt
if search_result['documents']:
    encrypted = search_result['documents'][0]['encrypted_content']
    plaintext = client.decrypt_result(encrypted)
    print(plaintext)
```

### Using Postman

1. Import the endpoints into Postman
2. Set Base URL: `http://localhost:5000`
3. Create requests with appropriate JSON payloads
4. Test role-based access control

## Running Tests

```bash
# Run all unit tests
python test_case.py

# Run specific test
python -m unittest test_case.TestAESEncryption.test_encrypt_decrypt_roundtrip -v

# Run with coverage
pip install coverage
coverage run -m unittest test_case
coverage report
coverage html
```

Test coverage includes:
- AES-256 encryption/decryption
- Context-aware token generation
- Access control enforcement
- Data ingestion and fingerprinting
- Secure search functionality

## Troubleshooting

### Issue: "No module named 'flask'"
**Solution:** Install Flask
```bash
pip install Flask==3.0.0
```

### Issue: "No module named 'cryptography'"
**Solution:** Install cryptography
```bash
pip install cryptography==41.0.7
```

### Issue: "CASE_MASTER_KEY not set"
**Solution:** Set the environment variable (see step 3 above)

### Issue: "Permission denied" on database
**Solution:** Check file permissions
```bash
# Linux/macOS
chmod 666 case_secure.db

# Windows - Run as Administrator or check folder permissions
```

### Issue: Port 5000 already in use
**Solution:** Use different port
```bash
python app.py --port 8080
```

### Issue: Decryption fails
**Ensure:**
- Using the same master key for encryption and decryption
- Token and ciphertext weren't corrupted
- Decryption is done client-side (not on server)

## Security Hardening for Production

### Before deploying to production:

1. **Use HTTPS/TLS**
   ```python
   from flask_talisman import Talisman
   Talisman(app)
   ```

2. **Add Rate Limiting**
   ```bash
   pip install Flask-Limiter
   ```

3. **Use Hardware Security Module for Keys**
   - Instead of environment variables
   - Use HSM (AWS CloudHSM, Azure Key Vault, etc.)

4. **Database Encryption**
   - Enable SQLite encryption with SQLCipher
   - Or use encrypted filesystem

5. **Key Rotation**
   - Implement key versioning
   - Rotate master key periodically
   - Re-encrypt all data with new key

6. **Input Validation**
   - Validate all inputs
   - Sanitize user input
   - Implement request size limits

7. **Logging & Monitoring**
   - Use structured logging (JSON)
   - Send logs to SIEM
   - Monitor for anomalies

8. **Backup & Recovery**
   - Encrypted backups
   - Test disaster recovery
   - Key backup procedures

9. **Access Control**
   - Implement OAuth2/OIDC
   - Add request signing
   - Use API keys with expiry

10. **Testing**
    - Load testing
    - Security testing
    - Penetration testing

### Example: Hardened Production Setup

```python
from flask import Flask
from flask_talisman import Talisman
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import logging

app = Flask(__name__)

# HTTPS/Security Headers
Talisman(app, 
    force_https=True,
    strict_transport_security=True,
    strict_transport_security_max_age=31536000
)

# Rate Limiting
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=443,
        ssl_context='adhoc',  # or use proper certificates
        debug=False  # NEVER debug in production
    )
```

## Performance Tuning

### Database Optimization

```python
# Add indexes for faster searches
conn = sqlite3.connect('case_secure.db')
conn.execute('''
    CREATE INDEX idx_fingerprint ON search_fingerprints(encrypted_fingerprint)
''')
conn.commit()
```

### Caching

```python
from flask_caching import Cache

cache = Cache(app, config={'CACHE_TYPE': 'simple'})

@cache.cached(timeout=3600)
def get_frequently_used_data():
    return search_service.get_search_history()
```

### Connection Pooling

```python
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    'sqlite:///case_secure.db',
    poolclass=QueuePool,
    pool_size=10,
    max_overflow=20
)
```

## Next Steps

1. **Read the README.md** for detailed architecture and use cases
2. **Explore the API** with the provided examples
3. **Run the demo** to understand the workflow
4. **Customize for your use case** (extend models, add features)
5. **Deploy with proper security** (see hardening section)
6. **Monitor and maintain** (logs, backups, key rotation)

## Support & Documentation

- **README.md** - System architecture and overview
- **test_case.py** - Unit tests and examples
- **client_example.py** - Client library usage
- **API Routes (api/routes.py)** - Endpoint documentation

---

**Ready to secure your data? Let's go! 🔐**
