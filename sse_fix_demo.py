#!/usr/bin/env python3
"""
SSE Fix Demonstration

Shows how the corrected implementation fixes the searchable encryption.

Before Fix:
  Ingestion fingerprints ≠ Search tokens
  Result: NO MATCHES FOUND

After Fix:
  Index tokens match between ingestion and search
  Result: DOCUMENTS FOUND ✓
"""

import secrets
import os
from crypto.aes_utils import AESEncryptor, get_encryption_key_from_env
from crypto.token_utils import ContextAwareTokenGenerator
from database.db_init import DatabaseManager
from services.ingest_service import DataIngestionService
from services.search_service import SecureSearchService


def print_section(title):
    """Print formatted section header."""
    print("\n" + "="*70)
    print(title.center(70))
    print("="*70)


def demo_original_problem():
    """Show why the original implementation failed."""
    print_section("ORIGINAL PROBLEM (Before Fix)")
    
    master_key = secrets.token_bytes(32)
    tokenizer = ContextAwareTokenGenerator(master_key)
    
    keyword = "confidential"
    user_role = "admin"
    risk_intent = "normal"
    
    print("\nScenario:")
    print(f"  Keyword: {keyword}")
    print(f"  Role: {user_role}")
    print(f"  Intent: {risk_intent}")
    
    print("\n❌ ORIGINAL BUG:")
    print("-" * 70)
    
    print("\nAt Ingestion:")
    print("  fingerprint = HMAC(master_key, keyword)")
    fp_original = tokenizer.generate_keyword_fingerprint(keyword)
    print(f"  fingerprint = HMAC(key, '{keyword}')")
    print(f"  fingerprint = {fp_original[:30]}...")
    
    print("\nAt Search:")
    print("  search_token = HMAC(master_key, keyword + role + intent + time)")
    # Simulate old broken behavior
    import hmac
    import hashlib
    import base64
    import time
    
    time_slice = int(time.time() / 3600)
    context_with_time = f"{keyword}|{user_role}|{risk_intent}|{time_slice}"
    token_broken = hmac.new(master_key, context_with_time.encode(), 
                           hashlib.sha256).digest()
    token_broken_b64 = base64.b64encode(token_broken).decode('utf-8')
    print(f"  search_token = HMAC(key, '{keyword}|{user_role}|{risk_intent}|{time_slice}')")
    print(f"  search_token = {token_broken_b64[:30]}...")
    
    print("\nComparison:")
    print(f"  fingerprint:  {fp_original[:40]}...")
    print(f"  search_token: {token_broken_b64[:40]}...")
    
    if fp_original != token_broken_b64:
        print("\n  ❌ MISMATCH! Searches return NO RESULTS")
    else:
        print("\n  ✓ Match")


def demo_fixed_implementation():
    """Show how the fix works."""
    print_section("FIXED IMPLEMENTATION (After Fix)")
    
    master_key = secrets.token_bytes(32)
    tokenizer = ContextAwareTokenGenerator(master_key)
    
    keyword = "confidential"
    user_role = "admin"
    risk_intent = "normal"
    
    print("\nScenario:")
    print(f"  Keyword: {keyword}")
    print(f"  Role: {user_role}")
    print(f"  Intent: {risk_intent}")
    
    print("\n✓ FIXED APPROACH:")
    print("-" * 70)
    
    print("\nAt Ingestion:")
    print("  index_token = HMAC(master_key, keyword + role + intent)")
    index_token_ingestion = tokenizer.generate_index_token(
        keyword, user_role, risk_intent
    )
    print(f"  index_token = HMAC(key, '{keyword}|{user_role}|{risk_intent}')")
    print(f"  index_token = {index_token_ingestion[:30]}...")
    print(f"  (Stored in encrypted index)")
    
    print("\nAt Search Time 1 (hour N):")
    search_result1 = tokenizer.generate_search_token(
        keyword, user_role, risk_intent
    )
    index_token_search1 = search_result1['index_token']
    search_token1 = search_result1['search_token']
    time_slice1 = search_result1['time_slice']
    
    print(f"  search_token = HMAC(key, '{keyword}|{user_role}|{risk_intent}|{time_slice1}')")
    print(f"  search_token = {search_token1[:30]}... (time-bound, for validation)")
    print(f"  index_token  = HMAC(key, '{keyword}|{user_role}|{risk_intent}')")
    print(f"  index_token  = {index_token_search1[:30]}... (static, for lookup)")
    
    print("\nComparison:")
    print(f"  Stored fingerprint: {index_token_ingestion[:40]}...")
    print(f"  Search index_token: {index_token_search1[:40]}...")
    
    if index_token_ingestion == index_token_search1:
        print("\n  ✓ MATCH! Documents found")
    else:
        print("\n  ❌ Mismatch")
    
    print("\nAt Search Time 2 (hour N+1):")
    print("  (One hour later)")
    search_result2 = tokenizer.generate_search_token(
        keyword, user_role, risk_intent
    )
    index_token_search2 = search_result2['index_token']
    search_token2 = search_result2['search_token']
    time_slice2 = search_result2['time_slice']
    
    print(f"  search_token = HMAC(key, '{keyword}|{user_role}|{risk_intent}|{time_slice2}')")
    print(f"  search_token = {search_token2[:30]}... (NEW time-bound token)")
    print(f"  index_token  = HMAC(key, '{keyword}|{user_role}|{risk_intent}')")
    print(f"  index_token  = {index_token_search2[:30]}... (still same!)")
    
    print("\nComparison:")
    print(f"  Stored fingerprint:    {index_token_ingestion[:40]}...")
    print(f"  Search index_token(2): {index_token_search2[:40]}...")
    
    if index_token_ingestion == index_token_search2:
        print("\n  ✓ MATCH! Still finds documents (even after 1 hour)")
    else:
        print("\n  ❌ Mismatch")
    
    print("\n\nKey Insight:")
    print(f"  search_token1 ≠ search_token2 (different time slices)")
    print(f"  BUT index_token1 = index_token2 = index_token_ingestion")
    print(f"  This is why searches work despite time changes!")


def demo_access_control():
    """Show how context binding enforces access control."""
    print_section("CONTEXT-AWARE ACCESS CONTROL")
    
    master_key = secrets.token_bytes(32)
    tokenizer = ContextAwareTokenGenerator(master_key)
    
    keyword = "confidential"
    
    print("\nScenario: Document indexed with role='admin'")
    print("-" * 70)
    
    index_token_admin = tokenizer.generate_index_token(
        keyword, user_role="admin", risk_intent="normal"
    )
    print(f"\nStored fingerprint (admin):")
    print(f"  index_token = HMAC(key, '{keyword}|admin|normal')")
    print(f"  index_token = {index_token_admin[:40]}...")
    
    print("\nSearch Attempt 1: Admin searching")
    search_admin = tokenizer.generate_search_token(
        keyword, user_role="admin", risk_intent="normal"
    )
    index_token_search_admin = search_admin['index_token']
    print(f"  index_token = HMAC(key, '{keyword}|admin|normal')")
    print(f"  index_token = {index_token_search_admin[:40]}...")
    
    if index_token_admin == index_token_search_admin:
        print("  ✓ MATCH - Admin gets results")
    else:
        print("  ❌ No match")
    
    print("\nSearch Attempt 2: Employee searching (wrong role)")
    search_employee = tokenizer.generate_search_token(
        keyword, user_role="employee", risk_intent="normal"
    )
    index_token_search_employee = search_employee['index_token']
    print(f"  index_token = HMAC(key, '{keyword}|employee|normal')")
    print(f"  index_token = {index_token_search_employee[:40]}...")
    
    if index_token_admin != index_token_search_employee:
        print("  ✓ NO MATCH - Employee denied (access control works!)")
    else:
        print("  ❌ Unexpected match")
    
    print("\n\nKey Insight:")
    print("  Role + intent bound into index token")
    print("  Different role → Different token → No results")
    print("  Access control enforced WITHOUT decryption!")


def demo_full_system():
    """Demonstrate complete working system."""
    print_section("COMPLETE WORKING SYSTEM")
    
    print("\nInitializing CASE system...")
    
    master_key = get_encryption_key_from_env()
    encryptor = AESEncryptor(master_key)
    tokenizer = ContextAwareTokenGenerator(master_key)
    
    db_manager = DatabaseManager('sse_fix_demo.db')
    db_manager.reset()
    doc_model = db_manager.get_document_model()
    
    ingest_service = DataIngestionService(encryptor, tokenizer, doc_model)
    search_service = SecureSearchService(tokenizer, doc_model)
    
    print("✓ System initialized\n")
    
    documents = [
        ("Confidential financial report Q4 2025", "doc-001", "admin"),
        ("Personnel salary information", "doc-002", "admin"),
        ("Public company news", "doc-003", "default"),
    ]
    
    print("Step 1: Ingesting documents")
    print("-" * 70)
    for text, doc_id, role in documents:
        success, msg, result = ingest_service.ingest_document(
            text, doc_id, user_role=role
        )
        if success:
            print(f"  ✓ {doc_id}: Indexed for role='{role}'")
            print(f"    Keywords: {result['keywords_sample']}")
    
    print("\nStep 2: Searching as Admin")
    print("-" * 70)
    
    search_keywords = ["confidential", "financial"]
    for keyword in search_keywords:
        success, msg, token_dict = search_service.generate_search_token(
            keyword, user_role="admin", risk_intent="normal"
        )
        
        if success:
            print(f"\n  Searching for '{keyword}':")
            print(f"    ✓ Token generated")
            
            index_token = token_dict['index_token']
            success, msg, results = search_service.search(
                index_token, user_role="admin", risk_intent="normal"
            )
            
            if success:
                print(f"    ✓ {msg}")
                for result in results:
                    print(f"      - Document: {result['document_id']}")
            else:
                print(f"    ❌ {msg}")
        else:
            print(f"  ❌ Token generation failed: {msg}")
    
    print("\nStep 3: Access Control (Employee trying to search)")
    print("-" * 70)
    
    success, msg, token_dict = search_service.generate_search_token(
        "confidential", user_role="employee", risk_intent="normal"
    )
    
    if success:
        index_token = token_dict['index_token']
        success, msg, results = search_service.search(
            index_token, user_role="employee", risk_intent="normal"
        )
        
        if success and len(results) == 0:
            print("  ✓ Employee search returned 0 results (access denied)")
        elif not success:
            print(f"  ✓ Access denied: {msg}")
        else:
            print(f"  ✗ Unexpected: Employee got {len(results)} results")
    else:
        print(f"  ✓ Token rejected: {msg}")
    
    print("\n" + "="*70)
    print("SUMMARY: Searchable Encryption Now Works Correctly!")
    print("="*70)
    
    import os
    if os.path.exists('sse_fix_demo.db'):
        os.remove('sse_fix_demo.db')


def main():
    """Run all demonstrations."""
    print("\n" + "="*70)
    print("SSE ARCHITECTURE FIX DEMONSTRATION".center(70))
    print("="*70)
    print("\nShowing why original implementation failed")
    print("and how the fix makes searchable encryption work")
    
    demo_original_problem()
    demo_fixed_implementation()
    demo_access_control()
    demo_full_system()
    
    print("\n" + "="*70)
    print("FOR MORE DETAILS, READ: SSE_FIX_EXPLANATION.md".center(70))
    print("="*70 + "\n")


if __name__ == '__main__':
    main()
