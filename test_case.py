#!/usr/bin/env python3
"""
Unit tests for CASE system components.
"""

import unittest
import secrets
import time
import sqlite3
import os
import gc
from crypto.aes_utils import AESEncryptor
from crypto.token_utils import ContextAwareTokenGenerator, TokenValidator
from database.models import SecureDocument
from services.ingest_service import DataIngestionService
from services.search_service import SecureSearchService


class TestAESEncryption(unittest.TestCase):
    """Test AES-256-GCM encryption."""
    
    def setUp(self):
        self.master_key = secrets.token_bytes(32)
        self.encryptor = AESEncryptor(self.master_key)
    
    def test_encrypt_decrypt_roundtrip(self):
        """Test that encryption and decryption work correctly."""
        plaintext = "Secret financial data"
        encrypted = self.encryptor.encrypt(plaintext)
        decrypted = self.encryptor.decrypt(encrypted)
        self.assertEqual(plaintext, decrypted)
    
    def test_different_encryptions_produce_different_ciphertexts(self):
        """Test that same plaintext produces different ciphertexts (due to random IV)."""
        plaintext = "Test data"
        encrypted1 = self.encryptor.encrypt(plaintext)
        encrypted2 = self.encryptor.encrypt(plaintext)
        self.assertNotEqual(encrypted1, encrypted2)
    
    def test_encryption_key_validation(self):
        """Test that invalid key sizes are rejected."""
        with self.assertRaises(ValueError):
            AESEncryptor(secrets.token_bytes(16))
    
    def test_tampering_detection(self):
        """Test that tampered ciphertext is detected."""
        plaintext = "Test data"
        encrypted = self.encryptor.encrypt(plaintext)
        
        tampered = encrypted[:-10] + "XXXXXXXXXXXX"
        
        with self.assertRaises(Exception):
            self.encryptor.decrypt(tampered)


class TestContextAwareTokens(unittest.TestCase):
    """Test context-aware token generation."""
    
    def setUp(self):
        self.master_key = secrets.token_bytes(32)
        self.token_gen = ContextAwareTokenGenerator(self.master_key)
    
    def test_same_context_produces_same_token(self):
        """Test that same context produces same token."""
        keyword = "financial"
        token1 = self.token_gen.generate_search_token(keyword, "admin", "normal", 1000000)
        token2 = self.token_gen.generate_search_token(keyword, "admin", "normal", 1000000)
        self.assertEqual(token1, token2)
    
    def test_different_keyword_produces_different_token(self):
        """Test that different keywords produce different tokens."""
        token1 = self.token_gen.generate_search_token("financial", "admin", "normal", 1000000)
        token2 = self.token_gen.generate_search_token("personnel", "admin", "normal", 1000000)
        self.assertNotEqual(token1, token2)
    
    def test_different_role_produces_different_token(self):
        """Test that different roles produce different tokens."""
        keyword = "financial"
        token1 = self.token_gen.generate_search_token(keyword, "admin", "normal", 1000000)
        token2 = self.token_gen.generate_search_token(keyword, "employee", "normal", 1000000)
        self.assertNotEqual(token1, token2)
    
    def test_different_intent_produces_different_token(self):
        """Test that different intents produce different tokens."""
        keyword = "financial"
        token1 = self.token_gen.generate_search_token(keyword, "admin", "normal", 1000000)
        token2 = self.token_gen.generate_search_token(keyword, "admin", "high-risk", 1000000)
        self.assertNotEqual(token1, token2)
    
    def test_different_time_produces_different_token(self):
        """Test that different time slices produce different tokens."""
        keyword = "financial"
        token1 = self.token_gen.generate_search_token(keyword, "admin", "normal", 1000000)
        token2 = self.token_gen.generate_search_token(keyword, "admin", "normal", 1000000 + 3600)
        self.assertNotEqual(token1, token2)
    
    def test_keyword_fingerprint_generation(self):
        """Test that keyword fingerprints are generated."""
        fingerprint = self.token_gen.generate_keyword_fingerprint("test")
        self.assertIsNotNone(fingerprint)
        self.assertTrue(len(fingerprint) > 0)


class TestAccessControl(unittest.TestCase):
    """Test access control and role-based permissions."""
    
    def test_admin_can_do_normal_search(self):
        """Test that admin can perform normal searches."""
        result, msg = TokenValidator.validate_context("test", "admin", "normal")
        self.assertTrue(result)
    
    def test_admin_can_do_high_risk_search(self):
        """Test that admin can perform high-risk searches."""
        result, msg = TokenValidator.validate_context("test", "admin", "high-risk")
        self.assertTrue(result)
    
    def test_employee_cannot_do_high_risk_search(self):
        """Test that employee cannot perform high-risk searches."""
        result, msg = TokenValidator.validate_context("test", "employee", "high-risk")
        self.assertFalse(result)
        self.assertIn("cannot perform", msg)
    
    def test_auditor_can_do_normal_search(self):
        """Test that auditor can perform normal searches."""
        result, msg = TokenValidator.validate_context("test", "auditor", "normal")
        self.assertTrue(result)
    
    def test_auditor_cannot_do_high_risk_search(self):
        """Test that auditor cannot perform high-risk searches."""
        result, msg = TokenValidator.validate_context("test", "auditor", "high-risk")
        self.assertFalse(result)
    
    def test_invalid_role_rejected(self):
        """Test that invalid roles are rejected."""
        result, msg = TokenValidator.validate_context("test", "hacker", "normal")
        self.assertFalse(result)
    
    def test_empty_keyword_rejected(self):
        """Test that empty keywords are rejected."""
        result, msg = TokenValidator.validate_context("", "admin", "normal")
        self.assertFalse(result)


class TestDataIngestion(unittest.TestCase):
    """Test document ingestion and fingerprinting."""
    
    def setUp(self):
        self.master_key = secrets.token_bytes(32)
        self.encryptor = AESEncryptor(self.master_key)
        self.token_gen = ContextAwareTokenGenerator(self.master_key)
        
        self.db_path = 'test_ingest.db'
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except:
                pass
        
        self.doc_model = SecureDocument(self.db_path)
        self.doc_model.create_tables()
        
        self.ingest_service = DataIngestionService(
            self.encryptor, self.token_gen, self.doc_model
        )
    
    def tearDown(self):
        gc.collect()
        import time as time_module
        time_module.sleep(0.1)
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except PermissionError:
                pass
    
    def test_ingest_document_success(self):
        """Test successful document ingestion."""
        text = "Financial report with sensitive data"
        success, msg, result = self.ingest_service.ingest_document(text, "doc-1")
        
        self.assertTrue(success)
        self.assertEqual(result['document_id'], "doc-1")
        self.assertGreater(result['keywords_count'], 0)
    
    def test_keyword_extraction(self):
        """Test that keywords are extracted correctly."""
        text = "Financial report analysis"
        keywords = self.ingest_service.extract_keywords(text)
        
        self.assertIn("financial", keywords)
        self.assertIn("report", keywords)
        self.assertIn("analysis", keywords)
    
    def test_stop_words_filtered(self):
        """Test that stop words are filtered."""
        text = "The financial and analysis is the best"
        keywords = self.ingest_service.extract_keywords(text)
        
        self.assertNotIn("the", keywords)
        self.assertNotIn("and", keywords)
        self.assertNotIn("is", keywords)
    
    def test_duplicate_documents_rejected(self):
        """Test that duplicate document IDs are rejected."""
        text = "Test data"
        doc_id = "dup-doc"
        
        success1, _, _ = self.ingest_service.ingest_document(text, doc_id)
        self.assertTrue(success1)
        
        success2, msg, _ = self.ingest_service.ingest_document(text, doc_id)
        self.assertFalse(success2)
        self.assertIn("already exists", msg)
    
    def test_fingerprints_generated(self):
        """Test that fingerprints are generated for keywords."""
        keywords = ["test", "data", "security"]
        fingerprints = self.ingest_service.generate_fingerprints(keywords)
        
        self.assertEqual(len(fingerprints), len(keywords))
        
        for fp in fingerprints:
            self.assertIn('keyword', fp)
            self.assertIn('fingerprint', fp)
            self.assertIn('keyword_hash', fp)


class TestSecureSearch(unittest.TestCase):
    """Test secure search functionality."""
    
    def setUp(self):
        self.master_key = secrets.token_bytes(32)
        self.encryptor = AESEncryptor(self.master_key)
        self.token_gen = ContextAwareTokenGenerator(self.master_key)
        
        self.db_path = 'test_search.db'
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except:
                pass
        
        self.doc_model = SecureDocument(self.db_path)
        self.doc_model.create_tables()
        
        self.ingest_service = DataIngestionService(
            self.encryptor, self.token_gen, self.doc_model
        )
        self.search_service = SecureSearchService(self.token_gen, self.doc_model)
        
        text = "Financial data report"
        self.ingest_service.ingest_document(text, "doc-1")
    
    def tearDown(self):
        gc.collect()
        import time as time_module
        time_module.sleep(0.1)
        if os.path.exists(self.db_path):
            try:
                os.remove(self.db_path)
            except PermissionError:
                pass
    
    def test_token_generation_success(self):
        """Test successful token generation."""
        success, msg, token = self.search_service.generate_search_token(
            "financial", "admin", "normal"
        )
        
        self.assertTrue(success)
        self.assertIsNotNone(token)
        self.assertTrue(len(token) > 0)
    
    def test_search_success(self):
        """Test successful search."""
        success, msg, token = self.search_service.generate_search_token(
            "financial", "admin", "normal"
        )
        
        search_success, search_msg, results = self.search_service.search(
            token, "admin", "normal"
        )
        
        self.assertTrue(search_success)
    
    def test_access_denied_for_employee_high_risk(self):
        """Test that employee cannot perform high-risk search."""
        success, msg, token = self.search_service.generate_search_token(
            "financial", "employee", "high-risk"
        )
        
        self.assertFalse(success)
    
    def test_audit_logging(self):
        """Test that searches are logged."""
        success, msg, token = self.search_service.generate_search_token(
            "financial", "admin", "normal"
        )
        
        self.search_service.search(token, "admin", "normal")
        
        history = self.search_service.get_search_history()
        self.assertGreater(len(history), 0)


def run_tests():
    """Run all tests."""
    unittest.main(argv=[''], verbosity=2, exit=False)


if __name__ == '__main__':
    run_tests()
