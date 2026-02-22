import hmac
import hashlib
import time
import base64
from datetime import datetime, timedelta, timezone
from typing import Dict


class ContextAwareTokenGenerator:
    def __init__(self, master_key: bytes):
        if len(master_key) != 32:
            raise ValueError("Master key must be 32 bytes")
        self.master_key = master_key

    def get_time_slice(self, timestamp=None, window_hours=1):
        if timestamp is None:
            timestamp = time.time()
        return str(int(timestamp / (3600 * window_hours)))

    def generate_index_token(self, keyword, role, intent):
        msg = f"{keyword}|{role}|{intent}"
        token = hmac.new(self.master_key, msg.encode(), hashlib.sha256).digest()
        return base64.b64encode(token).decode()

    def generate_search_token(self, keyword, role, intent="normal"):
        time_slice = self.get_time_slice()
        msg = f"{keyword}|{role}|{intent}|{time_slice}"
        token = hmac.new(self.master_key, msg.encode(), hashlib.sha256).digest()

        return {
            "search_token": base64.b64encode(token).decode(),
            "index_token": self.generate_index_token(keyword, role, intent),
            "expires_at": self.get_token_expiry_time().isoformat()
        }

    def get_token_expiry_time(self, window_hours=1):
        now = datetime.now(timezone.utc).replace(tzinfo=None)
        return now.replace(minute=0, second=0, microsecond=0) + timedelta(hours=window_hours)


class TokenValidator:
    ROLE_PERMISSIONS = {
        "default": ["normal"],
        "employee": ["normal"],
        "auditor": ["normal"],
        "admin": ["normal", "high-risk"]
    }

    @staticmethod
    def validate_context(role, intent):
        if role not in TokenValidator.ROLE_PERMISSIONS:
            return False
        return intent in TokenValidator.ROLE_PERMISSIONS[role]

    @staticmethod
    def validate_search_token(token):
        try:
            base64.b64decode(token, validate=True)
            return True
        except Exception:
            return False