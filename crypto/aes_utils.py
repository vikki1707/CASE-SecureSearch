import os
import secrets
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import base64


class AESEncryptor:
    """AES-256 encryption/decryption utility for secure data storage."""
    
    def __init__(self, master_key: bytes):
        """Initialize with a 32-byte master key for AES-256."""
        if len(master_key) != 32:
            raise ValueError("Master key must be 32 bytes for AES-256")
        self.master_key = master_key
        self.backend = default_backend()
    
    def encrypt(self, plaintext: str) -> str:
        """
        Encrypt plaintext using AES-256-GCM.
        Returns base64-encoded (iv + ciphertext + tag).
        """
        if isinstance(plaintext, str):
            plaintext = plaintext.encode('utf-8')
        
        iv = secrets.token_bytes(12)
        cipher = Cipher(
            algorithms.AES(self.master_key),
            modes.GCM(iv),
            backend=self.backend
        )
        encryptor = cipher.encryptor()
        ciphertext = encryptor.update(plaintext) + encryptor.finalize()
        
        encrypted_payload = iv + ciphertext + encryptor.tag
        return base64.b64encode(encrypted_payload).decode('utf-8')
    
    def decrypt(self, encrypted_data: str) -> str:
        """
        Decrypt encrypted data (base64-encoded iv + ciphertext + tag).
        Returns plaintext string.
        """
        encrypted_payload = base64.b64decode(encrypted_data.encode('utf-8'))
        
        iv = encrypted_payload[:12]
        ciphertext = encrypted_payload[12:-16]
        tag = encrypted_payload[-16:]
        
        cipher = Cipher(
            algorithms.AES(self.master_key),
            modes.GCM(iv, tag),
            backend=self.backend
        )
        decryptor = cipher.decryptor()
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        
        return plaintext.decode('utf-8')


def get_encryption_key_from_env(env_var: str = 'CASE_MASTER_KEY') -> bytes:
    """
    Retrieve master encryption key from environment variable.
    If not set, generate a test key (NOT FOR PRODUCTION).
    """
    key_str = os.getenv(env_var)
    
    if key_str:
        key_bytes = base64.b64decode(key_str)
        if len(key_bytes) != 32:
            raise ValueError(f"Master key from {env_var} must be 32 bytes")
        return key_bytes
    
    return secrets.token_bytes(32)
