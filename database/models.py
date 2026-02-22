import sqlite3
import json


class SecureDocument:
    def __init__(self, db_path):
        self.db_path = db_path

    def create_tables(self):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        cur.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            document_id TEXT PRIMARY KEY,
            encrypted_content TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        cur.execute("""
        CREATE TABLE IF NOT EXISTS search_fingerprints (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            document_id TEXT,
            encrypted_fingerprint TEXT,
            user_role TEXT,
            risk_intent TEXT,
            keyword_hash TEXT,
            UNIQUE(document_id, encrypted_fingerprint, user_role, risk_intent)
        )
        """)

        conn.commit()
        conn.close()

    def insert_document(self, doc_id, encrypted_content):
        try:
            conn = sqlite3.connect(self.db_path)
            cur = conn.cursor()
            cur.execute(
                "INSERT INTO documents VALUES (?, ?, CURRENT_TIMESTAMP)",
                (doc_id, encrypted_content)
            )
            conn.commit()
            conn.close()
            return True
        except:
            return False

    def insert_fingerprints(self, doc_id, fps):
        try:
            conn = sqlite3.connect(self.db_path)
            cur = conn.cursor()

            for fp in fps:
                cur.execute("""
                INSERT INTO search_fingerprints
                (document_id, encrypted_fingerprint, user_role, risk_intent, keyword_hash)
                VALUES (?, ?, ?, ?, ?)
                """, (
                    doc_id,
                    fp["index_token"],
                    fp["user_role"],
                    fp["risk_intent"],
                    fp["keyword_hash"]
                ))

            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print("FP error:", e)
            return False

    def search(self, index_token, role, intent):
        conn = sqlite3.connect(self.db_path)
        cur = conn.cursor()

        cur.execute("""
        SELECT d.document_id, d.encrypted_content
        FROM documents d
        JOIN search_fingerprints s
        ON d.document_id = s.document_id
        WHERE s.encrypted_fingerprint = ?
          AND s.user_role = ?
          AND s.risk_intent = ?
        """, (index_token, role, intent))

        res = [{"document_id": r[0], "encrypted_content": r[1]} for r in cur.fetchall()]
        conn.close()
        return res