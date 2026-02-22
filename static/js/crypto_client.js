class ClientCryptoUtils {
  static async importKey(keyBase64) {
    if (!keyBase64 || typeof keyBase64 !== 'string') {
      throw new Error('Master key must be a valid base64 string');
    }

    try {
      const keyData = Uint8Array.from(atob(keyBase64), c => c.charCodeAt(0));
      
      if (keyData.length !== 32) {
        throw new Error(`Master key must be exactly 32 bytes. Received: ${keyData.length} bytes`);
      }

      return await window.crypto.subtle.importKey(
        'raw',
        keyData,
        { name: 'AES-GCM' },
        false,
        ['encrypt', 'decrypt']
      );
    } catch (error) {
      throw new Error(`Failed to import key: ${error.message}`);
    }
  }

  static async encryptAES256GCM(plaintext, masterKeyBase64) {
    if (!plaintext) throw new Error('Plaintext cannot be empty');
    if (!masterKeyBase64) throw new Error('Master key is required');

    try {
      const key = await this.importKey(masterKeyBase64);
      
      const plainBuffer = typeof plaintext === 'string' 
        ? new TextEncoder().encode(plaintext)
        : plaintext;

      const iv = window.crypto.getRandomValues(new Uint8Array(12));

      const ciphertext = await window.crypto.subtle.encrypt(
        { name: 'AES-GCM', iv: iv },
        key,
        plainBuffer
      );

      const encryptedPayload = new Uint8Array(iv.length + ciphertext.byteLength);
      encryptedPayload.set(iv);
      encryptedPayload.set(new Uint8Array(ciphertext), iv.length);

      return {
        encrypted_content: btoa(String.fromCharCode.apply(null, encryptedPayload)),
        iv: btoa(String.fromCharCode.apply(null, iv))
      };
    } catch (error) {
      throw new Error(`Encryption failed: ${error.message}`);
    }
  }

  static extractKeywords(text) {
    if (!text || typeof text !== 'string') {
      return [];
    }

    const stopWords = new Set([
      'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
      'of', 'with', 'by', 'from', 'is', 'are', 'was', 'were', 'be', 'been',
      'has', 'have', 'do', 'does', 'did', 'will', 'would', 'could', 'should',
      'may', 'might', 'can', 'this', 'that', 'these', 'those', 'i', 'you',
      'he', 'she', 'it', 'we', 'they', 'what', 'which', 'who', 'when', 'where',
      'why', 'how', 'all', 'each', 'every', 'both', 'few', 'more', 'most',
      'some', 'such', 'no', 'nor', 'not', 'only', 'same', 'so', 'than', 'too',
      'very', 'just'
    ]);

    const words = text.toLowerCase().match(/\b[a-z]{3,}\b/g) || [];
    const filtered = words.filter(w => !stopWords.has(w));
    
    return Array.from(new Set(filtered));
  }

  static async generateHMAC(message, masterKeyBase64) {
    if (!masterKeyBase64) throw new Error('Master key is required for HMAC');
    if (!message) throw new Error('Message cannot be empty');

    try {
      const keyData = Uint8Array.from(atob(masterKeyBase64), c => c.charCodeAt(0));
      
      const key = await window.crypto.subtle.importKey(
        'raw',
        keyData,
        { name: 'HMAC', hash: 'SHA-256' },
        false,
        ['sign']
      );

      const messageData = typeof message === 'string'
        ? new TextEncoder().encode(message)
        : message;

      const signature = await window.crypto.subtle.sign(
        'HMAC',
        key,
        messageData
      );

      return btoa(String.fromCharCode.apply(null, new Uint8Array(signature)));
    } catch (error) {
      throw new Error(`HMAC generation failed: ${error.message}`);
    }
  }

  static async generateKeywordTokens(keywords, masterKeyBase64, role, intent) {
    if (!Array.isArray(keywords)) {
      throw new Error('Keywords must be an array');
    }

    const tokens = {};

    for (const keyword of keywords) {
      const message = `${keyword}|${role}|${intent}`;
      const hmac = await this.generateHMAC(message, masterKeyBase64);
      tokens[keyword] = hmac;
    }

    return tokens;
  }
}

async function encryptAndPrepareIngestion(plaintext, masterKeyBase64, role, intent) {
  try {
    showAlert('🔐 Encrypting document locally...', 'info', true);

    const encryptionResult = await ClientCryptoUtils.encryptAES256GCM(plaintext, masterKeyBase64);
    
    showAlert('📝 Extracting keywords...', 'info', true);

    const keywords = ClientCryptoUtils.extractKeywords(plaintext);
    
    if (keywords.length === 0) {
      showAlert('⚠️ Warning: No keywords extracted from document', 'warning');
    }

    showAlert('🔑 Generating encrypted keyword tokens...', 'info', true);

    const keywordTokens = await ClientCryptoUtils.generateKeywordTokens(
      keywords,
      masterKeyBase64,
      role,
      intent
    );

    return {
      success: true,
      encrypted_content: encryptionResult.encrypted_content,
      iv: encryptionResult.iv,
      keyword_tokens: keywordTokens,
      keywords_count: keywords.length
    };
  } catch (error) {
    return {
      success: false,
      error: error.message
    };
  }
}
