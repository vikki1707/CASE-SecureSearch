import hashlib
import math
from typing import List, Set


class BloomFilter:
    """
    Encrypted Bloom filter for efficient keyword probing detection.
    Prevents brute-force keyword guessing without full search.
    """
    
    def __init__(self, expected_elements: int = 1000, false_positive_rate: float = 0.01):
        """
        Initialize Bloom filter with optimal size.
        
        Args:
            expected_elements: Expected number of elements
            false_positive_rate: Acceptable false positive probability
        """
        self.size = self._optimal_size(expected_elements, false_positive_rate)
        self.hash_count = self._optimal_hash_count(self.size, expected_elements)
        self.bit_array = [False] * self.size
        self.element_count = 0
    
    @staticmethod
    def _optimal_size(n: int, p: float) -> int:
        """Calculate optimal bit array size."""
        if p <= 0 or p >= 1 or n <= 0:
            return 1000
        return max(1, int(-n * math.log(p) / (math.log(2) ** 2)))
    
    @staticmethod
    def _optimal_hash_count(m: int, n: int) -> int:
        """Calculate optimal number of hash functions."""
        if m <= 0 or n <= 0:
            return 1
        return max(1, int(m / n * math.log(2)))
    
    def _hash(self, item: str, seed: int) -> int:
        """Generate hash value using seeded hash."""
        h = hashlib.sha256()
        h.update(f"{item}:{seed}".encode())
        return int(h.hexdigest(), 16) % self.size
    
    def _get_hash_values(self, item: str) -> List[int]:
        """Get all hash positions for an item."""
        return [self._hash(item, i) for i in range(self.hash_count)]
    
    def add(self, item: str):
        """Add item to Bloom filter."""
        for hash_val in self._get_hash_values(item):
            self.bit_array[hash_val] = True
        self.element_count += 1
    
    def might_contain(self, item: str) -> bool:
        """Check if item might be in set (probabilistic)."""
        return all(self.bit_array[h] for h in self._get_hash_values(item))
    
    def add_batch(self, items: List[str]):
        """Add multiple items efficiently."""
        for item in items:
            self.add(item)
    
    def get_bit_array(self) -> List[int]:
        """Get bit array as list of integers."""
        return [1 if b else 0 for b in self.bit_array]
    
    def get_stats(self) -> dict:
        """Get Bloom filter statistics."""
        ones = sum(self.bit_array)
        return {
            'size': self.size,
            'hash_count': self.hash_count,
            'elements_added': self.element_count,
            'bits_set': ones,
            'fill_ratio': ones / self.size if self.size > 0 else 0
        }


class EncryptedBloomFilter:
    """
    Bloom filter encrypted with AES-GCM for server-side storage.
    Allows encrypted keyword probing detection without plaintext exposure.
    """
    
    def __init__(self, master_key: bytes, expected_elements: int = 1000):
        from crypto.aes_utils import AESEncryptor
        
        self.encryptor = AESEncryptor(master_key)
        self.bloom = BloomFilter(expected_elements)
    
    def add_keywords(self, keywords: List[str]):
        """Add encrypted keywords to Bloom filter."""
        encrypted_keywords = [self.encryptor.encrypt(kw) for kw in keywords]
        self.bloom.add_batch(encrypted_keywords)
    
    def serialize_encrypted(self) -> str:
        """Serialize Bloom filter and encrypt it."""
        import json
        
        bit_array = self.bloom.get_bit_array()
        metadata = {
            'size': self.bloom.size,
            'hash_count': self.bloom.hash_count,
            'elements': self.bloom.element_count,
            'bits': bit_array
        }
        
        json_data = json.dumps(metadata)
        return self.encryptor.encrypt(json_data)
    
    @staticmethod
    def deserialize_encrypted(encrypted_data: str, master_key: bytes):
        """Deserialize and decrypt Bloom filter."""
        import json
        from crypto.aes_utils import AESEncryptor
        
        encryptor = AESEncryptor(master_key)
        json_data = encryptor.decrypt(encrypted_data)
        metadata = json.loads(json_data)
        
        filter_obj = EncryptedBloomFilter(master_key)
        filter_obj.bloom.size = metadata['size']
        filter_obj.bloom.hash_count = metadata['hash_count']
        filter_obj.bloom.element_count = metadata['elements']
        filter_obj.bloom.bit_array = [bool(b) for b in metadata['bits']]
        
        return filter_obj


class BloomFilterIndex:
    """
    Per-document Bloom filter for quick negative checks.
    Used server-side to reject impossible searches efficiently.
    """
    
    def __init__(self, master_key: bytes = None):
        self.filters = {}
        self.master_key = master_key
    
    def create_document_filter(self, doc_id: str, keywords: List[str]):
        """Create Bloom filter for document keywords."""
        if self.master_key:
            filter_obj = EncryptedBloomFilter(self.master_key)
            filter_obj.add_keywords(keywords)
        else:
            filter_obj = BloomFilter()
            filter_obj.add_batch(keywords)
        
        self.filters[doc_id] = filter_obj
    
    def could_contain_keyword(self, doc_id: str, keyword: str) -> bool:
        """Check if document might contain keyword (uses Bloom filter)."""
        if doc_id not in self.filters:
            return True
        
        filter_obj = self.filters[doc_id]
        
        if isinstance(filter_obj, EncryptedBloomFilter):
            encrypted_kw = filter_obj.encryptor.encrypt(keyword)
            return filter_obj.bloom.might_contain(encrypted_kw)
        else:
            return filter_obj.might_contain(keyword)
    
    def batch_filter_documents(self, keyword: str, doc_ids: List[str]) -> List[str]:
        """Filter documents that might contain keyword."""
        return [
            doc_id for doc_id in doc_ids
            if self.could_contain_keyword(doc_id, keyword)
        ]
    
    def get_filter_stats(self, doc_id: str) -> dict:
        """Get statistics for document filter."""
        if doc_id not in self.filters:
            return {}
        
        filter_obj = self.filters[doc_id]
        
        if isinstance(filter_obj, EncryptedBloomFilter):
            return filter_obj.bloom.get_stats()
        else:
            return filter_obj.get_stats()
