let currentToken = null;
let tokenExpiryTime = null;
let tokenCountdownInterval = null;
let auditHistory = [];
let tokenCount = 0;
let searchCount = 0;

document.addEventListener('DOMContentLoaded', function() {
  loadInitialData();
  setupEventListeners();
  initTheme();
  restoreTokenCountdown();
});

function loadInitialData() {
  refreshStats();
}

function setupEventListeners() {
  document.getElementById('tokenForm').addEventListener('submit', function(e) {
    e.preventDefault();
  });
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

async function generateAccessToken() {
  const keyword = document.getElementById('tokenKeyword').value.trim();
  const intentNormal = document.getElementById('intentNormal').checked;
  
  if (!keyword) {
    showAlert('❌ Please enter a keyword', 'danger');
    return;
  }
  
  if (!intentNormal) {
    showAlert('❌ High-risk access is restricted to administrators', 'danger');
    return;
  }
  
  const intent = 'normal';
  
  showAlert('🔑 Generating encrypted tokens...', 'info', true);
  
  try {
    const response = await fetch('/token/generate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        keyword: keyword,
        user_role: 'employee',
        risk_intent: intent,
        token_owner_role: 'employee'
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
            ℹ️ <strong>Next Step:</strong> Copy both tokens to Step 2 and paste them manually to search.
          </p>
        </div>
      `;
      
      document.getElementById('tokenStatusArea').innerHTML = tokenStatusHTML;
      startTokenCountdown();
      
      showAlert('✅ Tokens created! Copy them to Step 2 to perform searches.', 'success');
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
    showAlert('❌ Please paste Index Token from admin', 'danger');
    return;
  }
  
  if (!searchTokenInput) {
    showAlert('❌ Please paste Search Token from admin', 'danger');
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
        user_role: 'employee',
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
      <td style="font-size: 12px;"><span class="badge ${entry.status === 'Created' || entry.status === 'Executed' ? 'badge-success' : 'badge-info'}">${entry.status}</span></td>
      <td style="font-size: 11px; color: var(--text-secondary);">${entry.details}</td>
    </tr>
  `).join('');
}

function refreshStats() {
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
