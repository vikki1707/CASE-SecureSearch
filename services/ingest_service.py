import uuid
import hashlib
import re


class DataIngestionService:
    def __init__(self, encryptor, token_gen, doc_model):
        self.encryptor = encryptor
        self.token_gen = token_gen
        self.doc_model = doc_model

    def extract_keywords(self, text):
        words = re.findall(r"[a-z]{3,}", text.lower())
        return list(set(words))

    def ingest_document(self, text, doc_id=None, metadata=None, role="default", intent="normal"):
        doc_id = doc_id or str(uuid.uuid4())
        encrypted = self.encryptor.encrypt(text)

        if not self.doc_model.insert_document(doc_id, encrypted):
            return False, "Duplicate document", {}

        keywords = self.extract_keywords(text)
        fps = []

        for kw in keywords:
            fps.append({
                "index_token": self.token_gen.generate_index_token(kw, role, intent),
                "keyword_hash": hashlib.sha256(kw.encode()).hexdigest(),
                "user_role": role,
                "risk_intent": intent
            })

        if not self.doc_model.insert_fingerprints(doc_id, fps):
            return False, "Fingerprint insert failed", {}

        return True, "Document ingested successfully", {
            "document_id": doc_id,
            "indexed_for_role": role,
            "indexed_for_intent": intent,
            "keywords_count": len(keywords),
            "fingerprints_count": len(fps)
        }

    def ingest_document_encrypted(self, encrypted_content, iv, keyword_tokens, doc_id=None, metadata=None, role="default", intent="normal", allowed_roles=None):
        """
        ZERO-TRUST INGESTION WITH ROLE-BOUND MULTI-INDEXING:
        Accepts pre-encrypted content and pre-computed encrypted keyword tokens from client.
        Server never decrypts and never extracts keywords.
        Indexes document for MULTIPLE roles to enable controlled sharing.
        
        Args:
            encrypted_content: Base64-encoded ciphertext (AES-256-GCM)
            iv: Base64-encoded initialization vector
            keyword_tokens: Dict[keyword -> Base64-encoded HMAC token for ingestion role]
            doc_id: Document ID (auto-generated if None)
            metadata: Optional metadata
            role: User role performing ingestion (for audit)
            intent: Risk intent (for audit)
            allowed_roles: List of roles that can search this document
                          Example: ["admin", "employee"]
                          If None, defaults to [role] (ingestion role only)
        """
        
        if not encrypted_content or not isinstance(encrypted_content, str):
            return False, "Invalid encrypted_content", {}
        
        if not iv or not isinstance(iv, str):
            return False, "Invalid iv", {}
        
        if not keyword_tokens or not isinstance(keyword_tokens, dict):
            return False, "Invalid keyword_tokens", {}
        
        try:
            doc_id = doc_id or str(uuid.uuid4())
            
            if not allowed_roles:
                allowed_roles = [role]
            
            if not isinstance(allowed_roles, list):
                allowed_roles = [allowed_roles]
            
            combined_encrypted = encrypted_content
            
            if not self.doc_model.insert_document(doc_id, combined_encrypted):
                return False, "Duplicate document ID", {}

            fps = []
            total_index_tokens = 0
            
            for keyword, hmac_token in keyword_tokens.items():
                for allowed_role in allowed_roles:
                    index_token = self.token_gen.generate_index_token(keyword, allowed_role, intent)
                    
                    fps.append({
                        "index_token": index_token,
                        "keyword_hash": hashlib.sha256(f"{keyword}|{allowed_role}|{intent}".encode()).hexdigest(),
                        "user_role": allowed_role,
                        "risk_intent": intent
                    })
                    total_index_tokens += 1

            if not self.doc_model.insert_fingerprints(doc_id, fps):
                return False, "Fingerprint insert failed", {}

            return True, "Document encrypted and indexed for multiple roles (zero-trust)", {
                "document_id": doc_id,
                "indexed_for_roles": allowed_roles,
                "indexed_for_intent": intent,
                "keywords_count": len(keyword_tokens),
                "fingerprints_count": total_index_tokens,
                "roles_indexed": len(allowed_roles)
            }
        except Exception as e:
            return False, f"Error during zero-trust ingestion: {str(e)}", {}