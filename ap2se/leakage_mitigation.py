import secrets
import time
import hashlib
from typing import List, Dict, Any
from datetime import datetime, timedelta


class LeakageMitigationEngine:
    """
    Practical leakage mitigation techniques:
    - Time-bound trapdoors (expire quickly)
    - Query randomization (add noise)
    - Result padding (fixed-size responses)
    - Nonce-based token generation
    """
    
    def __init__(self, master_key: bytes):
        self.master_key = master_key
        self.query_log = []  # Track query patterns
    
    def generate_time_bound_trapdoor(self, keyword: str, time_window: int = 3600,
                                     timestamp: float = None) -> Dict[str, Any]:
        """
        Generate time-bound trapdoor that expires after time_window seconds.
        
        Args:
            keyword: Search keyword
            time_window: Validity window in seconds (default: 1 hour)
            timestamp: Optional timestamp for testing
        
        Returns:
            Dict with trapdoor, expiry time, and metadata
        """
        if timestamp is None:
            timestamp = time.time()
        
        time_slice = int(timestamp / time_window)
        
        trapdoor = hashlib.pbkdf2_hmac(
            'sha256',
            f"{keyword}:{time_slice}".encode(),
            self.master_key,
            iterations=100000
        )
        
        expiry_time = timestamp + time_window
        
        return {
            'trapdoor': trapdoor.hex(),
            'keyword': keyword,
            'generated_at': datetime.fromtimestamp(timestamp),
            'expires_at': datetime.fromtimestamp(expiry_time),
            'time_window': time_window,
            'time_slice': time_slice
        }
    
    def validate_trapdoor_expiry(self, trapdoor_metadata: Dict[str, Any]) -> bool:
        """Check if trapdoor has expired."""
        expiry = trapdoor_metadata['expires_at']
        
        if isinstance(expiry, str):
            expiry = datetime.fromisoformat(expiry)
        
        return datetime.now() < expiry
    
    def generate_nonce_token(self, keyword: str, nonce_size: int = 16) -> Dict[str, str]:
        """
        Generate query with random nonce to prevent query replay.
        
        Args:
            keyword: Search keyword
            nonce_size: Nonce size in bytes
        
        Returns:
            Dict with keyword, nonce, and combined token
        """
        nonce = secrets.token_hex(nonce_size)
        
        combined = f"{keyword}:{nonce}".encode()
        token = hashlib.sha256(combined).hexdigest()
        
        return {
            'keyword': keyword,
            'nonce': nonce,
            'token': token,
            'timestamp': time.time()
        }
    
    def add_dummy_queries(self, real_queries: List[str], 
                         dummy_count: int = 3) -> List[Dict[str, Any]]:
        """
        Add dummy queries to hide real search patterns.
        
        Args:
            real_queries: List of actual search queries
            dummy_count: Number of dummy queries per real query
        
        Returns:
            Mixed list of real and dummy queries
        """
        result = []
        
        for query in real_queries:
            result.append({
                'query': query,
                'is_dummy': False,
                'timestamp': time.time()
            })
            
            for _ in range(dummy_count):
                dummy_query = secrets.token_hex(8)
                result.append({
                    'query': dummy_query,
                    'is_dummy': True,
                    'timestamp': time.time()
                })
        
        secrets.SystemRandom().shuffle(result)
        return result
    
    def pad_results(self, results: List[str], target_size: int = None,
                   padding_mode: str = 'fixed') -> List[str]:
        """
        Pad search results to fixed size to hide result count.
        
        Args:
            results: Actual search results
            target_size: Target padded size (if None, use max observed)
            padding_mode: 'fixed' (pad to constant size) or 'percentile' (pad to percentile)
        
        Returns:
            Padded results
        """
        if target_size is None:
            target_size = max(len(results) * 2, 100)
        
        if len(results) >= target_size:
            return results[:target_size]
        
        padding_count = target_size - len(results)
        dummy_results = [secrets.token_hex(16) for _ in range(padding_count)]
        
        padded = results + dummy_results
        secrets.SystemRandom().shuffle(padded)
        
        return padded
    
    def log_query_pattern(self, query: str, doc_count: int, 
                         role: str = 'unknown'):
        """Log query pattern (without plaintext keyword)."""
        query_hash = hashlib.sha256(query.encode()).hexdigest()
        
        self.query_log.append({
            'timestamp': datetime.now(),
            'query_hash': query_hash,
            'result_count': doc_count,
            'role': role,
            'pattern_risk': self._estimate_pattern_risk(doc_count)
        })
    
    @staticmethod
    def _estimate_pattern_risk(result_count: int) -> str:
        """Estimate information leakage from result count."""
        if result_count == 0:
            return 'high'  # Empty result might reveal non-existence
        elif result_count == 1:
            return 'medium'  # Unique result is identifiable
        elif result_count < 10:
            return 'medium-low'
        else:
            return 'low'  # Many results hide patterns
    
    def get_query_statistics(self) -> Dict[str, Any]:
        """Get statistics about query patterns and leakage."""
        if not self.query_log:
            return {}
        
        result_counts = [entry['result_count'] for entry in self.query_log]
        
        return {
            'total_queries': len(self.query_log),
            'unique_queries': len(set(e['query_hash'] for e in self.query_log)),
            'avg_result_count': sum(result_counts) / len(result_counts),
            'min_result_count': min(result_counts),
            'max_result_count': max(result_counts),
            'high_risk_patterns': sum(1 for e in self.query_log if e['pattern_risk'] == 'high'),
            'queries_by_role': self._count_by_role()
        }
    
    def _count_by_role(self) -> Dict[str, int]:
        """Count queries by role."""
        counts = {}
        for entry in self.query_log:
            role = entry.get('role', 'unknown')
            counts[role] = counts.get(role, 0) + 1
        return counts


class AccessPatternObfuscation:
    """Techniques to obfuscate search access patterns."""
    
    def __init__(self):
        self.access_history = []
    
    def obfuscate_document_order(self, results: List[str]) -> List[str]:
        """Randomize document order to hide access patterns."""
        shuffled = results.copy()
        secrets.SystemRandom().shuffle(shuffled)
        return shuffled
    
    def add_random_delays(self, operations: List[Dict], 
                         min_delay: float = 0.01, 
                         max_delay: float = 0.1) -> List[Dict]:
        """Add random delays to operations to obfuscate timing."""
        for op in operations:
            delay = secrets.randbelow(int((max_delay - min_delay) * 1000)) / 1000 + min_delay
            op['delay'] = delay
        
        return operations
    
    def generate_decoy_accesses(self, real_access_indices: List[int],
                               total_documents: int,
                               decoy_count: int = 5) -> List[int]:
        """Generate decoy document accesses to hide real access pattern."""
        all_indices = set(range(total_documents))
        available = list(all_indices - set(real_access_indices))
        
        decoy_indices = secrets.SystemRandom().sample(
            available,
            min(decoy_count, len(available))
        )
        
        return real_access_indices + decoy_indices
    
    def log_access(self, doc_id: str, query_hash: str, is_real: bool = True):
        """Log document access."""
        self.access_history.append({
            'doc_id': doc_id,
            'query_hash': query_hash,
            'is_real': is_real,
            'timestamp': datetime.now()
        })
    
    def get_obfuscation_effectiveness(self) -> Dict[str, Any]:
        """Measure obfuscation effectiveness."""
        real_accesses = sum(1 for e in self.access_history if e['is_real'])
        total_accesses = len(self.access_history)
        
        return {
            'total_accesses': total_accesses,
            'real_accesses': real_accesses,
            'decoy_accesses': total_accesses - real_accesses,
            'decoy_ratio': (total_accesses - real_accesses) / total_accesses if total_accesses > 0 else 0
        }


class ResultEncryption:
    """Encrypt individual search results to prevent leakage."""
    
    def __init__(self, master_key: bytes):
        from crypto.aes_utils import AESEncryptor
        self.encryptor = AESEncryptor(master_key)
    
    def encrypt_result(self, result: str, metadata: Dict = None) -> Dict[str, str]:
        """Encrypt individual search result."""
        encrypted_data = self.encryptor.encrypt(result)
        
        return {
            'encrypted_data': encrypted_data,
            'metadata': metadata,
            'encrypted_at': datetime.now().isoformat()
        }
    
    def encrypt_results(self, results: List[str]) -> List[Dict]:
        """Encrypt multiple results."""
        return [self.encrypt_result(r) for r in results]
    
    def decrypt_result(self, encrypted_data: str) -> str:
        """Decrypt result client-side."""
        return self.encryptor.decrypt(encrypted_data)


class InformationLeakageAnalyzer:
    """
    Analyze potential information leakage from search patterns.
    Educational tool for understanding leakage risks.
    """
    
    @staticmethod
    def analyze_result_count_leakage(result_counts: Dict[str, int]) -> Dict[str, Any]:
        """Analyze leakage from result counts."""
        results = list(result_counts.values())
        unique_counts = len(set(results))
        
        return {
            'total_queries': len(results),
            'unique_result_counts': unique_counts,
            'result_count_distinctiveness': unique_counts / len(results) if results else 0,
            'leakage_risk': 'high' if unique_counts > len(results) * 0.5 else 'low'
        }
    
    @staticmethod
    def analyze_query_frequency_leakage(query_frequencies: Dict[str, int]) -> Dict[str, Any]:
        """Analyze leakage from repeated queries."""
        frequencies = list(query_frequencies.values())
        
        repeated_queries = sum(1 for f in frequencies if f > 1)
        
        return {
            'total_unique_queries': len(frequencies),
            'repeated_queries': repeated_queries,
            'repetition_ratio': repeated_queries / len(frequencies) if frequencies else 0,
            'max_repetition': max(frequencies) if frequencies else 0,
            'leakage_risk': 'high' if repeated_queries > 0 else 'low'
        }
    
    @staticmethod
    def analyze_access_pattern_leakage(access_sequence: List[str]) -> Dict[str, Any]:
        """Analyze leakage from document access patterns."""
        from collections import Counter
        
        doc_counts = Counter(access_sequence)
        
        return {
            'total_accesses': len(access_sequence),
            'unique_documents': len(doc_counts),
            'access_distribution': dict(doc_counts.most_common(5)),
            'leakage_risk': 'high' if len(doc_counts) < len(access_sequence) * 0.1 else 'low'
        }
