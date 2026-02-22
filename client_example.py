#!/usr/bin/env python3
"""
CASE Client Example
Demonstrates how to use the CASE API for secure document search.
"""

import requests
import json
import sys
import secrets
import base64
from crypto.aes_utils import AESEncryptor, get_encryption_key_from_env


class CASEClient:
    """Client for interacting with CASE server."""
    
    def __init__(self, server_url: str = "http://localhost:5000", 
                 master_key: bytes = None):
        self.server_url = server_url.rstrip('/')
        
        if master_key is None:
            master_key = get_encryption_key_from_env()
        
        self.master_key = master_key
        self.encryptor = AESEncryptor(master_key)
    
    def ingest_document(self, text: str, doc_id: str = None, 
                       metadata: dict = None) -> dict:
        """Ingest a document."""
        payload = {
            'text': text,
            'id': doc_id,
            'metadata': metadata or {}
        }
        
        response = requests.post(
            f"{self.server_url}/ingest",
            json=payload
        )
        
        return response.json()
    
    def generate_token(self, keyword: str, user_role: str, 
                      risk_intent: str = "normal") -> dict:
        """Generate a search token."""
        payload = {
            'keyword': keyword,
            'user_role': user_role,
            'risk_intent': risk_intent
        }
        
        response = requests.post(
            f"{self.server_url}/token/generate",
            json=payload
        )
        
        return response.json()
    
    def search(self, search_token: str, user_role: str, 
              risk_intent: str = "normal") -> dict:
        """Perform a search."""
        payload = {
            'search_token': search_token,
            'user_role': user_role,
            'risk_intent': risk_intent
        }
        
        response = requests.post(
            f"{self.server_url}/search",
            json=payload
        )
        
        return response.json()
    
    def decrypt_result(self, encrypted_content: str) -> str:
        """Decrypt search result client-side."""
        try:
            return self.encryptor.decrypt(encrypted_content)
        except Exception as e:
            return f"Decryption error: {str(e)}"
    
    def demo_search_workflow(self):
        """Demonstrate complete search workflow."""
        print("\n" + "=" * 70)
        print("CASE Client Demo: Complete Search Workflow")
        print("=" * 70)
        
        test_documents = [
            {
                "text": "Quarterly financial report showing 15% revenue growth.",
                "id": "financial-2025-q1",
                "metadata": {"type": "financial", "quarter": "Q1"}
            },
            {
                "text": "Annual cybersecurity assessment and vulnerability report.",
                "id": "security-2025-annual",
                "metadata": {"type": "security", "year": 2025}
            },
            {
                "text": "HR policy updates regarding remote work and benefits.",
                "id": "hr-policies-2025",
                "metadata": {"type": "hr", "version": "2.1"}
            }
        ]
        
        print("\n[STEP 1] Ingesting Documents to Server")
        print("-" * 70)
        
        for doc in test_documents:
            result = self.ingest_document(
                doc['text'], 
                doc['id'], 
                doc['metadata']
            )
            
            if result.get('success'):
                print(f"✓ Ingested: {doc['id']}")
                print(f"  Keywords found: {result['result'].get('keywords_sample', [])}")
            else:
                print(f"✗ Failed: {doc['id']} - {result.get('message')}")
        
        print("\n[STEP 2] Generating Context-Aware Search Tokens")
        print("-" * 70)
        
        keyword = "financial"
        user_role = "auditor"
        risk_intent = "normal"
        
        print(f"Searching for: '{keyword}'")
        print(f"User Role: {user_role}")
        print(f"Risk Intent: {risk_intent}")
        
        token_result = self.generate_token(keyword, user_role, risk_intent)
        
        if token_result.get('success'):
            search_token = token_result['search_token']
            expires_at = token_result['expires_at']
            print(f"\n✓ Token Generated Successfully")
            print(f"  Token (first 30 chars): {search_token[:30]}...")
            print(f"  Expires at: {expires_at}")
            print(f"  Token is context-aware and time-bound")
        else:
            print(f"\n✗ Failed: {token_result.get('message')}")
            return
        
        print("\n[STEP 3] Performing Secure Search")
        print("-" * 70)
        print("Sending: Encrypted token only (no plaintext!)")
        
        search_result = self.search(search_token, user_role, risk_intent)
        
        if search_result.get('success'):
            results = search_result.get('documents', [])
            print(f"\n✓ Search Successful")
            print(f"  Results Count: {len(results)}")
            
            if results:
                print(f"\n  First Result:")
                result = results[0]
                print(f"    Document ID: {result['document_id']}")
                print(f"    Encrypted (first 50 chars): {result['encrypted_content'][:50]}...")
                
                print(f"\n[STEP 4] Decrypting Result Client-Side")
                print("-" * 70)
                decrypted = self.decrypt_result(result['encrypted_content'])
                print(f"✓ Decrypted Content:")
                print(f"  {decrypted}")
        else:
            print(f"\n✗ Search Failed: {search_result.get('message')}")
        
        print("\n[STEP 5] Access Control Test")
        print("-" * 70)
        print("Employee trying to perform high-risk search...")
        
        token_result = self.generate_token("financial", "employee", "high-risk")
        
        if not token_result.get('success'):
            print(f"✓ Access Denied (as expected): {token_result.get('message')}")
        else:
            print(f"✗ Unexpected success (should be denied)")
        
        print("\n[STEP 6] View Audit Trail")
        print("-" * 70)
        
        response = requests.get(
            f"{self.server_url}/audit/search-history?limit=10"
        )
        audit_data = response.json()
        
        if audit_data.get('success'):
            history = audit_data.get('history', [])
            print(f"Total searches logged: {len(history)}")
            
            if history:
                print(f"\nRecent searches:")
                for i, entry in enumerate(history[:3], 1):
                    status = "✓" if entry['success'] else "✗"
                    print(f"  {i}. {status} Role: {entry['user_role']:10} " +
                          f"Intent: {entry['risk_intent']:10} " +
                          f"Results: {entry['results_count']}")
        
        print("\n" + "=" * 70)
        print("Demo Complete!")
        print("=" * 70)


def main():
    """Main entry point."""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='CASE Client - Secure Document Search'
    )
    parser.add_argument(
        '--server',
        default='http://localhost:5000',
        help='Server URL (default: http://localhost:5000)'
    )
    parser.add_argument(
        '--demo',
        action='store_true',
        help='Run demo workflow'
    )
    
    args = parser.parse_args()
    
    print("\n" + "=" * 70)
    print("CASE Client Initialization")
    print("=" * 70)
    print(f"Server URL: {args.server}")
    
    try:
        client = CASEClient(args.server)
        print("✓ Client initialized successfully")
        print("✓ Encryption key loaded")
        
        if args.demo:
            client.demo_search_workflow()
        else:
            print("\nUsage:")
            print("  python client_example.py --demo           (Run demo workflow)")
            print("  python client_example.py --server URL     (Connect to custom server)")
    
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()
