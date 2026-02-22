let currentToken = null;
let tokenExpiryTime = null;
let tokenCountdownInterval = null;
let auditHistory = [];
let docCount = 0;
let tokenCount = 0;
let searchCount = 0;
let inputMode = 'text';

document.addEventListener('DOMContentLoaded', function() {
  loadInitialData();
  setupEventListeners();
  initTheme();
  restoreTokenCountdown();
  updateRiskWarning();
  updateTokenIntentWarning();
});

function loadInitialData() {
  refreshStats();
}

function setupEventListeners() {
  document.getElementById('ingestForm').addEventListener('submit', handleIngest);
  document.getElementById('tokenForm').addEventListener('submit', function(e) {
    e.preventDefault();
  });
  
  document.getElementById('tokenOwnerRole').addEventListener('change', updateTokenOwnerHint);
}

function switchInputMode(mode) {
  inputMode = mode;
  const textSection = document.getElementById('textInputSection');
  const fileSection = document.getElementById('fileInputSection');
  const textBtn = document.getElementById('modeTextBtn');
  const fileBtn = document.getElementById('modeFileBtn');
  
  if (mode === 'text') {
    textSection.style.display = 'block';
    fileSection.style.display = 'none';
    textBtn.style.background = 'var(--primary)';
    textBtn.style.color = 'white';
    fileBtn.style.background = 'var(--bg-alt)';
    fileBtn.style.color = 'var(--text)';
    document.getElementById('docText').required = true;
    document.getElementById('docFile').required = false;
  } else {
    textSection.style.display = 'none';
    fileSection.style.display = 'block';
    fileBtn.style.background = 'var(--primary)';
    fileBtn.style.color = 'white';
    textBtn.style.background = 'var(--bg-alt)';
    textBtn.style.color = 'var(--text)';
    document.getElementById('docText').required = false;
    document.getElementById('docFile').required = true;
  }
}

function updateTokenOwnerHint() {
  const ownerRole = document.getElementById('tokenOwnerRole').value;
  const hintEl = document.getElementById('tokenOwnerHint');
  
  if (ownerRole === 'admin') {
    hintEl.textContent = 'This token can be used by Admin users to search.';
  } else {
    hintEl.textContent = 'This token can be used by Employee users to search.';
  }
}

async function readFileContent(file) {
  const filename = file.name.toLowerCase();
  
  if (filename.endsWith('.txt')) {
    return await file.text();
  } else if (filename.endsWith('.pdf')) {
    return await extractPDFText(file);
  } else if (filename.endsWith('.docx')) {
    return await extractDOCXText(file);
  } else {
    throw new Error('Unsupported file type. Supported: TXT, PDF, DOCX');
  }
}

async function extractPDFText(file) {
  return await new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = async (e) => {
      try {
        const data = e.target.result;
        const pdfText = extractTextFromPDFBinary(data);
        resolve(pdfText || 'PDF content extracted');
      } catch (err) {
        reject(new Error('PDF text extraction failed: ' + err.message));
      }
    };
    reader.onerror = () => reject(new Error('Failed to read PDF file'));
    reader.readAsArrayBuffer(file);
  });
}

function extractTextFromPDFBinary(arrayBuffer) {
  const uint8Array = new Uint8Array(arrayBuffer);
  const binaryString = String.fromCharCode.apply(null, uint8Array);
  
  const textMatches = binaryString.match(/BT[\s\n]+(.*?)[\s\n]+ET/gs);
  if (textMatches && textMatches.length > 0) {
    let extractedText = textMatches.join(' ');
    extractedText = extractedText.replace(/BT|ET|\([^)]*\)|<[^>]*>|\/F\d+|\/Tf|Tj|TJ/g, ' ');
    extractedText = extractedText.replace(/[^\x20-\x7E\n]/g, '');
    return extractedText.trim() || 'PDF file content';
  }
  return 'PDF file content';
}

async function extractDOCXText(file) {
  return await new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = async (e) => {
      try {
        const data = e.target.result;
        const decompressed = await decompressDOCX(data);
        const xmlText = new TextDecoder().decode(decompressed);
        
        const textMatches = xmlText.match(/<w:t[^>]*>([^<]*)<\/w:t>/g);
        let extractedText = '';
        
        if (textMatches && textMatches.length > 0) {
          extractedText = textMatches.map(match => {
            const contentMatch = match.match(/>([^<]*)</);
            return contentMatch ? contentMatch[1] : '';
          }).join(' ');
        }
        
        resolve(extractedText.trim() || 'DOCX document content');
      } catch (err) {
        reject(new Error('DOCX extraction failed: ' + err.message));
      }
    };
    reader.onerror = () => reject(new Error('Failed to read DOCX file'));
    reader.readAsArrayBuffer(file);
  });
}

async function decompressDOCX(arrayBuffer) {
  try {
    const { decompress } = await import('https://cdn.jsdelivr.net/npm/pako@2.1.0/+esm');
    const compressed = new Uint8Array(arrayBuffer);
    
    const zip = await new Promise((res, rej) => {
      const xhr = new XMLHttpRequest();
      xhr.responseType = 'arraybuffer';
      xhr.onload = () => res(new Uint8Array(xhr.response));
      xhr.onerror = () => rej(new Error('Failed to load ZIP'));
      
      try {
        const view = new DataView(arrayBuffer);
        let offset = 0;
        while (offset < arrayBuffer.byteLength) {
          const sig = view.getUint32(offset, true);
          if (sig === 0x04034b50) {
            const nameLen = view.getUint16(offset + 26, true);
            const extraLen = view.getUint16(offset + 28, true);
            const compSize = view.getUint32(offset + 18, true);
            const headerSize = 30 + nameLen + extraLen;
            
            const nameBytes = new Uint8Array(arrayBuffer, offset + 30, nameLen);
            const name = new TextDecoder().decode(nameBytes);
            
            if (name.includes('document.xml')) {
              const compData = new Uint8Array(arrayBuffer, offset + headerSize, compSize);
              try {
                const decompressed = decompress ? decompress(compData) : compData;
                return decompressed;
              } catch (e) {
                return new TextDecoder().decode(compData);
              }
            }
            
            offset += headerSize + compSize;
          } else {
            break;
          }
        }
        res(compressed);
      } catch (e) {
        res(compressed);
      }
    });
    return zip;
  } catch (e) {
    return new Uint8Array(arrayBuffer);
  }
}

async function handleIngest(e) {
  e.preventDefault();
  
  let text = '';
  let filename = '';
  const intent = document.getElementById('ingestIntent').value;
  
  if (inputMode === 'text') {
    text = document.getElementById('docText').value.trim();
    if (!text) {
      showAlert('❌ Please enter document text', 'danger');
      return;
    }
    if (text.length < 10) {
      showAlert('❌ Document must be at least 10 characters', 'danger');
      return;
    }
  } else {
    const fileInput = document.getElementById('docFile');
    const file = fileInput.files[0];
    
    if (!file) {
      showAlert('❌ Please select a file to upload', 'danger');
      return;
    }
    
    filename = file.name;
    showAlert('📖 Reading file content...', 'info', true);
    
    try {
      text = await readFileContent(file);
      if (!text || text.length < 10) {
        showAlert('❌ File content must be at least 10 characters', 'danger');
        return;
      }
    } catch (error) {
      showAlert('❌ Error reading file: ' + error.message, 'danger');
      return;
    }
  }
  
  try {
    const masterKeyInput = prompt('🔑 ENTER Master Key for LOCAL encryption:\n\n(Demo: Use your base64-encoded 32-byte AES-256 key)\n\nExample: Xd7Fk9mL2pQr3sT4uV5wX6yZ8aB1cD2eF3gH4iJ5kL6mN7oP8qR9sT0uV1wX2y\n\n⚠️ WARNING: This key is ONLY used in your browser. Never sent to server.', '');
    
    if (!masterKeyInput) {
      showAlert('❌ Encryption cancelled', 'info');
      return;
    }
    
    showAlert('🔐 [STEP 1] Encrypting document locally (AES-256-GCM)...', 'info', true);
    
    const encResult = await encryptAndPrepareIngestion(text, masterKeyInput, 'admin', intent);
    
    if (!encResult.success) {
      showAlert('❌ ' + (encResult.error || 'Encryption failed'), 'danger');
      return;
    }

    showAlert('📤 [STEP 2] Uploading encrypted document to server...', 'info', true);
    
    const allowedRoles = [];
    if (document.getElementById('allowedRoleAdmin').checked) {
      allowedRoles.push('admin');
    }
    if (document.getElementById('allowedRoleEmployee').checked) {
      allowedRoles.push('employee');
    }
    
    if (allowedRoles.length === 0) {
      showAlert('❌ Please select at least one role that can search this document', 'danger');
      return;
    }
    
    const payload = {
      encrypted_content: encResult.encrypted_content,
      iv: encResult.iv,
      keyword_tokens: encResult.keyword_tokens,
      role: 'admin',
      intent: intent,
      allowed_roles: allowedRoles
    };

    const response = await fetch('/ingest', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload)
    });
    
    if (!response.ok) {
      const errorData = await response.json();
      showAlert('❌ ' + (errorData.message || `HTTP ${response.status}: ${response.statusText}`), 'danger');
      return;
    }
    
    const data = await response.json();
    
    if (data.success) {
      docCount++;
      const rolesDisplay = (data.indexed_for_roles || allowedRoles).map(r => r === 'admin' ? '🔑 Admin' : '👨‍💼 Employee').join(', ');
      const status = `
        <div style="background: rgba(34, 197, 94, 0.1); border: 1px solid rgba(34, 197, 94, 0.3); border-radius: 6px; padding: 16px;">
          <h4 style="margin: 0 0 12px; color: var(--success);">✅ Document Encrypted & Stored Securely</h4>
          <p style="margin: 8px 0; font-size: 14px;">
            <strong>Document ID:</strong> <code>${data.doc_id}</code>
          </p>
          <p style="margin: 8px 0; font-size: 14px;">
            <strong>Keywords Indexed:</strong> ${encResult.keywords_count}
          </p>
          <p style="margin: 8px 0; font-size: 14px;">
            <strong>Role-Bound Index Tokens:</strong> ${data.fingerprints_count || (encResult.keywords_count * allowedRoles.length)}
          </p>
          <p style="margin: 8px 0; font-size: 14px;">
            <strong>Searchable By:</strong> ${rolesDisplay}
          </p>
          
          <div style="margin: 12px 0 0; background: rgba(34, 197, 94, 0.1); padding: 10px; border-radius: 4px; border-left: 4px solid var(--success); font-weight: bold;">
            <p style="margin: 0 0 8px; color: var(--success);">🔐 ROLE-BOUND MULTI-INDEXING ENABLED</p>
            <ul style="margin: 0; padding-left: 16px; font-size: 11px; color: var(--success);">
              <li>✅ Plaintext encrypted locally in browser (AES-256-GCM)</li>
              <li>✅ Keywords extracted locally (no server involvement)</li>
              <li>✅ Separate index tokens generated for each allowed role</li>
              <li>✅ Server received ONLY: encrypted_content + encrypted_tokens</li>
              <li>✅ Only selected roles can search this document</li>
              <li>❌ Plaintext NEVER transmitted over network</li>
              <li>❌ Master key NEVER sent to server</li>
              <li>❌ Server NEVER decrypts data</li>
            </ul>
          </div>

          <div style="margin: 12px 0 0; background: rgba(251, 146, 60, 0.1); padding: 10px; border-radius: 4px; border-left: 4px solid var(--warning);">
            <p style="margin: 0 0 4px; font-weight: bold; color: var(--warning);">📊 Verify in DevTools:</p>
            <p style="margin: 4px 0; font-size: 11px; color: var(--text-secondary);">
              Press F12 → Network tab → Check POST /ingest request<br/>
              Payload shows ONLY Base64 encrypted data, NO plaintext visible
            </p>
          </div>
        </div>
      `;
      
      document.getElementById('ingestStatus').innerHTML = status;
      document.getElementById('ingestForm').reset();
      showAlert('✅ Document encrypted locally, indexed for ' + rolesDisplay + ', and stored securely!', 'success');
      refreshStats();
      addAuditEntry('Encrypt', 'Role-Bound Ingestion', 'Stored', `Doc ID: ${data.doc_id} | Searchable By: ${rolesDisplay}`);
    } else {
      showAlert('❌ ' + (data.message || 'Storage failed'), 'danger');
    }
  } catch (error) {
    console.error('Ingest error:', error);
    showAlert('❌ Error: ' + error.message, 'danger');
  }
}

async function generateAccessToken() {
  const keyword = document.getElementById('tokenKeyword').value.trim();
  const intent = document.getElementById('tokenIntent').value;
  const tokenOwnerRole = document.getElementById('tokenOwnerRole').value;
  
  if (!keyword) {
    showAlert('❌ Please enter a keyword', 'danger');
    return;
  }
  
  showAlert('🔑 Generating encrypted tokens...', 'info', true);
  
  try {
    const response = await fetch('/token/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        keyword: keyword,
        user_role: 'admin',
        risk_intent: intent,
        token_owner_role: tokenOwnerRole
      })
    });
    
    if (!response.ok) {
      const errorData = await response.json();
      showAlert('❌ ' + (errorData.message || `HTTP ${response.status}`), 'danger');
      return;
    }
    
    const data = await response.json();
    
    if (data.success) {
      tokenCount++;
      
      const now = new Date().getTime();
      const threeMinutesMs = 3 * 60 * 1000;
      tokenExpiryTime = now + threeMinutesMs;
      
      const tokenStatusHTML = `
        <div style="background: rgba(34, 197, 94, 0.1); border: 1px solid rgba(34, 197, 94, 0.3); border-radius: 6px; padding: 16px;">
          <h4 style="margin: 0 0 12px; color: var(--success);">✅ Encrypted Tokens Generated</h4>
          
          <div style="background: white; padding: 12px; border-radius: 4px; margin-bottom: 12px; border: 1px solid var(--border);">
            <p style="margin: 0 0 8px; font-size: 12px; color: var(--text-secondary); font-weight: bold;">📋 Index Token:</p>
            <div style="font-size: 11px; word-break: break-all; background: var(--bg-alt); padding: 8px; border-radius: 4px; color: var(--text-secondary); max-height: 60px; overflow-y: auto; font-family: monospace;">
              ${data.index_token}
            </div>
            <button class="token-copy-btn" style="font-size: 11px; padding: 4px 8px; margin-top: 8px;" onclick="copyToClipboard('${data.index_token}')">📋 Copy Index Token</button>
          </div>

          <div style="background: white; padding: 12px; border-radius: 4px; margin-bottom: 12px; border: 1px solid var(--border);">
            <p style="margin: 0 0 8px; font-size: 12px; color: var(--text-secondary); font-weight: bold;">🔑 Search Token:</p>
            <div style="font-size: 11px; word-break: break-all; background: var(--bg-alt); padding: 8px; border-radius: 4px; color: var(--text-secondary); max-height: 60px; overflow-y: auto; font-family: monospace;">
              ${data.search_token}
            </div>
            <button class="token-copy-btn" style="font-size: 11px; padding: 4px 8px; margin-top: 8px;" onclick="copyToClipboard('${data.search_token}')">📋 Copy Search Token</button>
          </div>
          
          <div style="background: rgba(251, 146, 60, 0.1); padding: 12px; border-radius: 4px; border-left: 4px solid var(--warning);">
            <p style="margin: 0 0 8px; font-size: 13px; font-weight: bold;">⏱️ Token Validity:</p>
            <div id="tokenCountdown" style="font-size: 18px; font-weight: bold; color: var(--warning); text-align: center; font-family: monospace;">
              03:00
            </div>
            <p style="margin: 8px 0 0; font-size: 11px; color: var(--text-secondary); text-align: center;">
              Valid for 3 minutes
            </p>
          </div>
          
          <p style="margin: 12px 0 0; font-size: 11px; color: var(--text-secondary); background: rgba(59, 130, 246, 0.1); padding: 8px; border-radius: 4px;">
            ℹ️ <strong>Next Step:</strong> Copy both tokens to Step 3 and paste them manually to search.
          </p>
        </div>
      `;
      
      document.getElementById('tokenStatusArea').innerHTML = tokenStatusHTML;
      startTokenCountdown();
      
      showAlert('✅ Tokens created! Copy them to Step 3 to perform searches.', 'success');
      refreshStats();
      addAuditEntry('Generate', 'Token Pair', 'Created', `Access Level: ${intent}`);
    } else {
      showAlert('❌ ' + (data.message || 'Failed to generate tokens'), 'danger');
    }
  } catch (error) {
    console.error('Token generation error:', error);
    showAlert('❌ Network error: ' + error.message, 'danger');
  }
}

function restoreTokenCountdown() {
  const savedExpiry = sessionStorage.getItem('tokenExpiryTime');
  if (savedExpiry) {
    tokenExpiryTime = parseInt(savedExpiry);
    const now = new Date().getTime();
    const distance = tokenExpiryTime - now;
    
    if (distance > 0) {
      const countdownEl = document.getElementById('tokenCountdown');
      if (countdownEl && countdownEl.innerHTML === '03:00') {
        startTokenCountdown();
      }
    }
  }
}

function startTokenCountdown() {
  if (tokenCountdownInterval) {
    clearInterval(tokenCountdownInterval);
  }
  
  sessionStorage.setItem('tokenExpiryTime', tokenExpiryTime.toString());
  
  const updateCountdown = function() {
    const now = new Date().getTime();
    const distance = tokenExpiryTime - now;
    
    if (distance <= 0) {
      clearInterval(tokenCountdownInterval);
      const countdownEl = document.getElementById('tokenCountdown');
      if (countdownEl) {
        countdownEl.innerHTML = '00:00';
        countdownEl.style.color = 'var(--danger)';
      }
      sessionStorage.removeItem('tokenExpiryTime');
      showAlert('⚠️ Access token expired. Generate a new token to continue.', 'warning');
      currentToken = null;
      return;
    }
    
    const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
    const seconds = Math.floor((distance % (1000 * 60)) / 1000);
    
    const countdownDisplay = String(minutes).padStart(2, '0') + ':' + String(seconds).padStart(2, '0');
    const countdownEl = document.getElementById('tokenCountdown');
    if (countdownEl) {
      countdownEl.innerHTML = countdownDisplay;
      if (distance < 60000) {
        countdownEl.style.color = 'var(--danger)';
      } else {
        countdownEl.style.color = 'var(--warning)';
      }
    }
  };
  
  updateCountdown();
  
  tokenCountdownInterval = setInterval(updateCountdown, 1000);
}

async function performTokenSearch() {
  const indexTokenInput = document.getElementById('indexTokenInput').value.trim();
  const searchTokenInput = document.getElementById('searchTokenInput').value.trim();
  
  if (!indexTokenInput) {
    showAlert('❌ Please paste Index Token from Step 2', 'danger');
    return;
  }
  
  if (!searchTokenInput) {
    showAlert('❌ Please paste Search Token from Step 2', 'danger');
    return;
  }
  
  showAlert('🔍 Executing encrypted search...', 'info', true);
  
  try {
    const response = await fetch('/search', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        search_token: searchTokenInput,
        index_token: indexTokenInput,
        user_role: 'admin',
        risk_intent: 'normal'
      })
    });
    
    if (!response.ok) {
      const errorData = await response.json();
      showAlert('❌ ' + (errorData.message || `HTTP ${response.status}`), 'danger');
      return;
    }
    
    const data = await response.json();
    
    if (data.success) {
      searchCount++;
      const count = data.results_count || 0;
      document.getElementById('resultCount').textContent = `${count} match${count !== 1 ? 'es' : ''}`;
      
      let resultsHTML = '';
      if (count > 0 && data.documents && data.documents.length > 0) {
        resultsHTML += `
          <div style="background: rgba(34, 197, 94, 0.1); border: 1px solid rgba(34, 197, 94, 0.3); border-radius: 6px; padding: 12px; margin-bottom: 12px;">
            <p style="margin: 0; font-size: 13px; color: var(--success);">
              ✅ Found <strong>${count}</strong> encrypted document(s) with matching encrypted data
            </p>
          </div>
        `;
        data.documents.forEach((doc, idx) => {
          const encContent = doc.encrypted_content || doc.content || 'Encrypted data';
          const contentSize = encContent.length || 0;
          const docId = doc.document_id || doc.id || 'Unknown';
          const resultId = `result_${docId}_${idx}`;
          
          resultsHTML += `
            <div style="background: white; border: 1px solid var(--border); border-radius: 6px; padding: 14px; margin-bottom: 10px;">
              <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 12px;">
                <div>
                  <div style="font-weight: bold; color: var(--text); font-size: 13px;">📄 Document ${idx + 1}</div>
                  <div style="font-size: 11px; color: var(--text-secondary);">ID: <code>${docId}</code></div>
                </div>
                <div style="background: rgba(34, 197, 94, 0.2); color: var(--success); padding: 4px 12px; border-radius: 4px; font-size: 11px; font-weight: bold;">
                  🔐 Encrypted
                </div>
              </div>
              
              <div id="${resultId}_encrypted" style="background: rgba(59, 130, 246, 0.05); border: 1px solid rgba(59, 130, 246, 0.2); padding: 10px; border-radius: 4px; margin-bottom: 12px;">
                <p style="margin: 0 0 8px; font-size: 11px; color: var(--text-secondary); font-weight: bold;">🔐 Encrypted Content (AES-256-GCM):</p>
                <div style="background: white; border: 1px solid var(--border); padding: 10px; border-radius: 4px; font-family: 'Courier New', monospace; font-size: 11px; line-height: 1.5; word-break: break-all; max-height: 150px; overflow-y: auto; color: #333;">
                  ${encContent}
                </div>
              </div>
              
              <div id="${resultId}_decrypted" style="display: none; background: rgba(34, 197, 94, 0.05); border: 1px solid rgba(34, 197, 94, 0.2); padding: 10px; border-radius: 4px; margin-bottom: 12px;">
                <p style="margin: 0 0 8px; font-size: 11px; color: var(--success); font-weight: bold;">✅ Decrypted Content (Client-Side):</p>
                <div style="background: white; border: 1px solid var(--border); padding: 10px; border-radius: 4px; font-family: 'Courier New', monospace; font-size: 11px; line-height: 1.5; word-break: break-word; max-height: 150px; overflow-y: auto; color: #333;" id="${resultId}_decrypted_text"></div>
                <p style="margin: 8px 0 0; font-size: 10px; color: var(--success); font-style: italic;">✅ Decrypted locally in browser. Server never saw plaintext or key.</p>
              </div>
              
              <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-bottom: 12px;">
                <div style="background: rgba(251, 146, 60, 0.05); border: 1px solid rgba(251, 146, 60, 0.2); padding: 8px; border-radius: 4px;">
                  <p style="margin: 0; font-size: 10px; color: var(--text-secondary); font-weight: bold;">📊 Content Size</p>
                  <p style="margin: 4px 0 0; font-size: 12px; font-weight: bold; color: var(--warning);">${contentSize} bytes</p>
                </div>
                <div style="background: rgba(34, 197, 94, 0.05); border: 1px solid rgba(34, 197, 94, 0.2); padding: 8px; border-radius: 4px;">
                  <p style="margin: 0; font-size: 10px; color: var(--text-secondary); font-weight: bold;">🔒 Algorithm</p>
                  <p style="margin: 4px 0 0; font-size: 12px; font-weight: bold; color: var(--success);">AES-256-GCM</p>
                </div>
              </div>
              
              <button type="button" class="btn btn-primary" style="font-size: 11px; padding: 6px 12px; margin-bottom: 12px; width: 100%;" onclick="decryptLocalContent('${resultId}', '${encContent.replace(/'/g, "\\'")}')">
                🔓 Decrypt Locally (Client-Side)
              </button>
              
              <div style="background: rgba(59, 130, 246, 0.05); border: 1px solid rgba(59, 130, 246, 0.2); padding: 10px; border-radius: 4px; font-size: 10px; line-height: 1.6;">
                <p style="margin: 0; font-weight: bold; color: var(--primary);">🛡️ Security Guarantee</p>
                <ul style="margin: 6px 0 0 0; padding-left: 16px; color: var(--text-secondary);">
                  <li>✅ Stored encrypted (AES-256-GCM)</li>
                  <li>✅ Searched without decryption (SSE tokens)</li>
                  <li>✅ Returned encrypted only</li>
                  <li>❌ Server never decrypts</li>
                  <li>🔐 Decryption is client-side only</li>
                </ul>
              </div>
            </div>
          `;
        });
      } else {
        resultsHTML = `
          <div style="background: rgba(255, 193, 7, 0.1); border: 1px solid rgba(255, 193, 7, 0.3); border-radius: 6px; padding: 12px; text-align: center;">
            <p style="margin: 0; color: var(--text-secondary); font-size: 12px;">
              ℹ️ No matches found. Check that tokens are valid and not expired.
            </p>
          </div>
        `;
      }
      
      document.getElementById('searchResults').innerHTML = resultsHTML;
      showAlert(`✅ Search completed: ${count} encrypted document(s) found`, 'success');
      refreshStats();
      addAuditEntry('Search', 'Manual Token Search', 'Executed', `Results: ${count}`);
    } else {
      showAlert('❌ ' + (data.message || 'Search failed'), 'danger');
    }
  } catch (error) {
    console.error('Search error:', error);
    showAlert('❌ Network error: ' + error.message, 'danger');
  }
}

function addAuditEntry(action, category, status, details) {
  auditHistory.unshift({
    timestamp: new Date().toLocaleTimeString(),
    action: action,
    category: category,
    status: status,
    details: details
  });
  
  if (auditHistory.length > 50) {
    auditHistory = auditHistory.slice(0, 50);
  }
  
  refreshAuditLog();
}

function refreshAuditLog() {
  const tbody = document.getElementById('auditBody');
  
  if (auditHistory.length === 0) {
    tbody.innerHTML = `
      <tr>
        <td colspan="5" style="text-align: center; color: var(--text-secondary); padding: 20px;">
          No activity yet
        </td>
      </tr>
    `;
    return;
  }
  
  tbody.innerHTML = auditHistory.map(entry => `
    <tr>
      <td style="font-size: 12px;">${entry.timestamp}</td>
      <td style="font-size: 12px;"><strong>${entry.action}</strong></td>
      <td style="font-size: 12px;">${entry.category}</td>
      <td style="font-size: 12px;"><span class="badge ${entry.status === 'Created' || entry.status === 'Stored' || entry.status === 'Executed' ? 'badge-success' : 'badge-info'}">${entry.status}</span></td>
      <td style="font-size: 11px; color: var(--text-secondary);">${entry.details}</td>
    </tr>
  `).join('');
}

function refreshStats() {
  document.getElementById('docCount').textContent = docCount;
  document.getElementById('tokenCount').textContent = tokenCount;
  document.getElementById('searchCount').textContent = searchCount;
}

function showAlert(message, type = 'info', temporary = false) {
  const alertsDiv = document.getElementById('alerts');
  const alertId = 'alert_' + Date.now();
  
  let icon = '🔵';
  if (type === 'success') icon = '✅';
  if (type === 'danger') icon = '❌';
  if (type === 'warning') icon = '⚠️';
  
  const alert = document.createElement('div');
  alert.className = `alert alert-${type}`;
  alert.id = alertId;
  alert.innerHTML = `
    <div class="alert-icon">${icon}</div>
    <div class="alert-content">${message}</div>
  `;
  
  alertsDiv.appendChild(alert);
  
  if (temporary) {
    setTimeout(() => {
      const el = document.getElementById(alertId);
      if (el) el.remove();
    }, 3000);
  }
}

function copyToClipboard(text) {
  navigator.clipboard.writeText(text).then(() => {
    const btn = event.target;
    btn.textContent = '✅ Copied';
    btn.classList.add('copied');
    setTimeout(() => {
      btn.textContent = '📋 Copy Token';
      btn.classList.remove('copied');
    }, 2000);
  });
}

function toggleTheme() {
  const isDark = document.body.classList.toggle('dark-mode');
  localStorage.setItem('theme', isDark ? 'dark' : 'light');
  
  const btn = document.getElementById('themeToggle');
  const span = btn.querySelector('span');
  
  if (isDark) {
    span.textContent = '☀️';
    btn.classList.add('active');
  } else {
    span.textContent = '🌙';
    btn.classList.remove('active');
  }
}

function initTheme() {
  const savedTheme = localStorage.getItem('theme');
  
  if (savedTheme === 'dark' || (!savedTheme && window.matchMedia('(prefers-color-scheme: dark)').matches)) {
    document.body.classList.add('dark-mode');
    document.getElementById('themeToggle').classList.add('active');
    document.getElementById('themeToggle').querySelector('span').textContent = '☀️';
  }
}

async function decryptLocalContent(resultId, encryptedContent) {
  const masterKeyInput = prompt('🔑 Enter Master Key for decryption:\n\n(Demo: Use your base64-encoded 32-byte AES-256 key)\n\nThis key never leaves your browser.', '');
  
  if (!masterKeyInput) {
    showAlert('❌ Decryption cancelled', 'info');
    return;
  }
  
  showAlert('🔓 Decrypting locally in browser...', 'info', true);
  
  try {
    const keyData = Uint8Array.from(atob(masterKeyInput), c => c.charCodeAt(0));
    
    if (keyData.length !== 32) {
      showAlert('❌ Master key must be 32 bytes (base64). Your key is ' + keyData.length + ' bytes.', 'danger');
      return;
    }
    
    const key = await window.crypto.subtle.importKey(
      'raw',
      keyData,
      { name: 'AES-GCM' },
      false,
      ['decrypt']
    );
    
    const encDataArray = Uint8Array.from(atob(encryptedContent), c => c.charCodeAt(0));
    
    const iv = encDataArray.slice(0, 12);
    const ciphertext = encDataArray.slice(12, -16);
    const tag = encDataArray.slice(-16);
    
    const decrypted = await window.crypto.subtle.decrypt(
      { name: 'AES-GCM', iv: iv },
      key,
      new Uint8Array([...ciphertext, ...tag])
    );
    
    const plaintext = new TextDecoder().decode(decrypted);
    
    document.getElementById(resultId + '_encrypted').style.display = 'none';
    document.getElementById(resultId + '_decrypted').style.display = 'block';
    document.getElementById(resultId + '_decrypted_text').textContent = plaintext;
    
    showAlert('✅ Content decrypted successfully (client-side only)!', 'success');
  } catch (error) {
    console.error('Decryption error:', error);
    showAlert('❌ Decryption failed: ' + error.message + '\n\nMake sure you entered the correct master key.', 'danger');
  }
}

function updateRiskWarning() {
  const intent = document.getElementById('ingestIntent').value;
  const warningDiv = document.getElementById('riskWarning');
  if (intent === 'high-risk') {
    warningDiv.style.display = 'block';
  } else {
    warningDiv.style.display = 'none';
  }
}

function updateTokenIntentWarning() {
  const intent = document.getElementById('tokenIntent');
  if (!intent) return;
  
  intent.addEventListener('change', function() {
    updateTokenIntentDisplay();
  });
  updateTokenIntentDisplay();
}

function updateTokenIntentDisplay() {
  const intent = document.getElementById('tokenIntent').value;
  const tokenStatusArea = document.getElementById('tokenStatusArea');
  
  if (intent === 'high-risk' && tokenStatusArea && tokenStatusArea.innerHTML.includes('Encrypted Tokens Generated')) {
    const intendWarning = `
      <div style="background: rgba(239, 68, 68, 0.1); border: 1px solid rgba(239, 68, 68, 0.3); padding: 12px; margin-top: 12px; border-radius: 4px; font-size: 11px; color: var(--danger);">
        <p style="margin: 0 0 6px; font-weight: bold;">⚠️ High-Risk Token:</p>
        <p style="margin: 0;">This token can ONLY search documents indexed with <strong>HIGH-RISK intent</strong>. It will NOT find normal documents.</p>
      </div>
    `;
    if (!tokenStatusArea.innerHTML.includes('High-Risk Token')) {
      tokenStatusArea.innerHTML += intendWarning;
    }
  }
}
