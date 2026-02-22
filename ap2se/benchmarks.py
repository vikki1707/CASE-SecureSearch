import time
import sys
import json
from typing import List, Dict, Tuple
import tracemalloc
from datetime import datetime


class PerformanceBenchmark:
    """Benchmark AP2SE system performance."""
    
    def __init__(self):
        self.results = {}
        self.start_memory = 0
        self.peak_memory = 0
    
    def measure_encryption_latency(self, encryptor, texts: List[str], 
                                   iterations: int = 10) -> Dict[str, float]:
        """Measure AES-256-GCM encryption latency."""
        
        total_time = 0
        total_bytes = 0
        
        for text in texts * iterations:
            start = time.perf_counter()
            encrypted = encryptor.encrypt(text)
            end = time.perf_counter()
            
            total_time += (end - start)
            total_bytes += len(encrypted)
        
        total_operations = len(texts) * iterations
        
        return {
            'operation': 'AES-256-GCM Encryption',
            'total_operations': total_operations,
            'total_bytes_encrypted': total_bytes,
            'total_time_ms': total_time * 1000,
            'avg_latency_ms': (total_time / total_operations) * 1000,
            'throughput_mbps': (total_bytes / (1024 * 1024)) / total_time if total_time > 0 else 0,
            'ops_per_second': total_operations / total_time if total_time > 0 else 0
        }
    
    def measure_decryption_latency(self, encryptor, encrypted_texts: List[str],
                                  iterations: int = 10) -> Dict[str, float]:
        """Measure AES-256-GCM decryption latency."""
        
        total_time = 0
        
        for encrypted_text in encrypted_texts * iterations:
            start = time.perf_counter()
            plaintext = encryptor.decrypt(encrypted_text)
            end = time.perf_counter()
            
            total_time += (end - start)
        
        total_operations = len(encrypted_texts) * iterations
        
        return {
            'operation': 'AES-256-GCM Decryption',
            'total_operations': total_operations,
            'total_time_ms': total_time * 1000,
            'avg_latency_ms': (total_time / total_operations) * 1000,
            'ops_per_second': total_operations / total_time if total_time > 0 else 0
        }
    
    def measure_tokenization_latency(self, tokenizer, texts: List[str],
                                    iterations: int = 10) -> Dict[str, float]:
        """Measure tokenization latency."""
        
        total_time = 0
        total_tokens = 0
        
        for text in texts * iterations:
            start = time.perf_counter()
            tokens = tokenizer.tokenize_words(text)
            end = time.perf_counter()
            
            total_time += (end - start)
            total_tokens += len(tokens)
        
        total_operations = len(texts) * iterations
        
        return {
            'operation': 'Tokenization',
            'total_operations': total_operations,
            'total_tokens_generated': total_tokens,
            'total_time_ms': total_time * 1000,
            'avg_latency_ms': (total_time / total_operations) * 1000,
            'tokens_per_second': total_tokens / total_time if total_time > 0 else 0,
            'ops_per_second': total_operations / total_time if total_time > 0 else 0
        }
    
    def measure_trapdoor_generation(self, trapdoor_gen, keywords: List[str],
                                   iterations: int = 10) -> Dict[str, float]:
        """Measure trapdoor token generation latency."""
        
        total_time = 0
        
        for keyword in keywords * iterations:
            start = time.perf_counter()
            trapdoor = trapdoor_gen.generate_time_bound_trapdoor(keyword)
            end = time.perf_counter()
            
            total_time += (end - start)
        
        total_operations = len(keywords) * iterations
        
        return {
            'operation': 'Trapdoor Generation',
            'total_operations': total_operations,
            'total_time_ms': total_time * 1000,
            'avg_latency_ms': (total_time / total_operations) * 1000,
            'ops_per_second': total_operations / total_time if total_time > 0 else 0
        }
    
    def measure_search_latency(self, search_fn, queries: List[str],
                              doc_count: int = 1000) -> Dict[str, float]:
        """Measure search operation latency."""
        
        total_time = 0
        total_results = 0
        
        for query in queries:
            start = time.perf_counter()
            results = search_fn(query)
            end = time.perf_counter()
            
            total_time += (end - start)
            total_results += len(results)
        
        total_operations = len(queries)
        
        return {
            'operation': 'Search (Fingerprint Matching)',
            'document_count': doc_count,
            'total_queries': total_operations,
            'total_results_returned': total_results,
            'total_time_ms': total_time * 1000,
            'avg_latency_ms': (total_time / total_operations) * 1000,
            'avg_results_per_query': total_results / total_operations if total_operations > 0 else 0,
            'queries_per_second': total_operations / total_time if total_time > 0 else 0
        }
    
    def measure_indexing_latency(self, indexer, documents: List[Tuple[str, str]],
                                iterations: int = 1) -> Dict[str, float]:
        """Measure index creation latency."""
        
        total_time = 0
        total_docs = 0
        
        for _ in range(iterations):
            start = time.perf_counter()
            for doc_id, content in documents:
                indexer.add_document(doc_id, content)
            end = time.perf_counter()
            
            total_time += (end - start)
            total_docs += len(documents)
        
        return {
            'operation': 'Index Creation',
            'total_documents': total_docs,
            'iterations': iterations,
            'total_time_ms': total_time * 1000,
            'avg_time_per_doc_ms': (total_time / total_docs) * 1000 if total_docs > 0 else 0,
            'docs_per_second': total_docs / total_time if total_time > 0 else 0
        }
    
    def measure_memory_usage(self, operation_fn, label: str) -> Dict[str, float]:
        """Measure peak memory usage during operation."""
        
        tracemalloc.start()
        self.start_memory = tracemalloc.get_traced_memory()[0]
        
        operation_fn()
        
        current, peak = tracemalloc.get_traced_memory()
        self.peak_memory = peak
        tracemalloc.stop()
        
        return {
            'operation': label,
            'start_memory_mb': self.start_memory / (1024 * 1024),
            'peak_memory_mb': peak / (1024 * 1024),
            'memory_used_mb': (peak - self.start_memory) / (1024 * 1024)
        }
    
    def measure_index_size(self, index_data: Dict) -> Dict[str, float]:
        """Estimate index size."""
        
        import sys
        
        index_size = sys.getsizeof(json.dumps(index_data))
        
        return {
            'operation': 'Index Size',
            'size_bytes': index_size,
            'size_kb': index_size / 1024,
            'size_mb': index_size / (1024 * 1024)
        }
    
    def run_full_benchmark(self, benchmark_config: Dict) -> Dict[str, any]:
        """Run complete benchmark suite."""
        
        print("\n" + "="*70)
        print("AP2SE PERFORMANCE BENCHMARKS")
        print("="*70)
        
        results = {
            'timestamp': datetime.now().isoformat(),
            'benchmarks': {}
        }
        
        # Encryption benchmark
        if 'encryption' in benchmark_config:
            print("\n[*] Benchmarking encryption...")
            encryptor = benchmark_config['encryption']['encryptor']
            texts = benchmark_config['encryption']['texts']
            
            enc_result = self.measure_encryption_latency(encryptor, texts)
            results['benchmarks']['encryption'] = enc_result
            
            print(f"    ✓ Throughput: {enc_result['throughput_mbps']:.2f} MB/s")
            print(f"    ✓ Avg Latency: {enc_result['avg_latency_ms']:.3f} ms")
        
        # Decryption benchmark
        if 'decryption' in benchmark_config:
            print("\n[*] Benchmarking decryption...")
            encryptor = benchmark_config['decryption']['encryptor']
            texts = benchmark_config['decryption']['texts']
            
            encrypted = [encryptor.encrypt(t) for t in texts]
            dec_result = self.measure_decryption_latency(encryptor, encrypted)
            results['benchmarks']['decryption'] = dec_result
            
            print(f"    ✓ Avg Latency: {dec_result['avg_latency_ms']:.3f} ms")
            print(f"    ✓ Ops/sec: {dec_result['ops_per_second']:.0f}")
        
        # Tokenization benchmark
        if 'tokenization' in benchmark_config:
            print("\n[*] Benchmarking tokenization...")
            tokenizer = benchmark_config['tokenization']['tokenizer']
            texts = benchmark_config['tokenization']['texts']
            
            tok_result = self.measure_tokenization_latency(tokenizer, texts)
            results['benchmarks']['tokenization'] = tok_result
            
            print(f"    ✓ Avg Latency: {tok_result['avg_latency_ms']:.3f} ms")
            print(f"    ✓ Tokens/sec: {tok_result['tokens_per_second']:.0f}")
        
        # Trapdoor generation benchmark
        if 'trapdoor' in benchmark_config:
            print("\n[*] Benchmarking trapdoor generation...")
            trapdoor_gen = benchmark_config['trapdoor']['generator']
            keywords = benchmark_config['trapdoor']['keywords']
            
            trap_result = self.measure_trapdoor_generation(trapdoor_gen, keywords)
            results['benchmarks']['trapdoor'] = trap_result
            
            print(f"    ✓ Avg Latency: {trap_result['avg_latency_ms']:.3f} ms")
            print(f"    ✓ Ops/sec: {trap_result['ops_per_second']:.0f}")
        
        # Search benchmark
        if 'search' in benchmark_config:
            print("\n[*] Benchmarking search...")
            search_fn = benchmark_config['search']['function']
            queries = benchmark_config['search']['queries']
            doc_count = benchmark_config['search'].get('doc_count', 1000)
            
            search_result = self.measure_search_latency(search_fn, queries, doc_count)
            results['benchmarks']['search'] = search_result
            
            print(f"    ✓ Avg Latency: {search_result['avg_latency_ms']:.3f} ms")
            print(f"    ✓ Queries/sec: {search_result['queries_per_second']:.0f}")
            print(f"    ✓ Avg results per query: {search_result['avg_results_per_query']:.1f}")
        
        print("\n" + "="*70)
        
        return results
    
    def print_comparison(self, encrypted_latency: float, plaintext_latency: float,
                        operation: str = "Operation"):
        """Print latency comparison between encrypted and plaintext."""
        
        overhead_factor = encrypted_latency / plaintext_latency if plaintext_latency > 0 else 1
        overhead_percent = (overhead_factor - 1) * 100
        
        print(f"\n{operation} Latency Comparison:")
        print(f"  Plaintext:  {plaintext_latency:.3f} ms")
        print(f"  Encrypted:  {encrypted_latency:.3f} ms")
        print(f"  Overhead:   {overhead_percent:.1f}% ({overhead_factor:.2f}x slower)")


class ThroughputAnalysis:
    """Analyze system throughput and scalability."""
    
    @staticmethod
    def analyze_document_throughput(doc_count: int, time_seconds: float) -> Dict[str, float]:
        """Analyze document processing throughput."""
        
        return {
            'documents': doc_count,
            'time_seconds': time_seconds,
            'throughput_docs_per_sec': doc_count / time_seconds if time_seconds > 0 else 0,
            'throughput_docs_per_hour': (doc_count / time_seconds * 3600) if time_seconds > 0 else 0
        }
    
    @staticmethod
    def analyze_query_throughput(query_count: int, time_seconds: float) -> Dict[str, float]:
        """Analyze query processing throughput."""
        
        return {
            'queries': query_count,
            'time_seconds': time_seconds,
            'throughput_queries_per_sec': query_count / time_seconds if time_seconds > 0 else 0,
            'throughput_queries_per_hour': (query_count / time_seconds * 3600) if time_seconds > 0 else 0
        }
    
    @staticmethod
    def estimate_scalability(base_throughput: float, document_count_increase: int) -> Dict[str, any]:
        """Estimate performance scaling with document count."""
        
        return {
            'base_throughput': base_throughput,
            'document_count_increase_percent': document_count_increase,
            'expected_overhead_percent': min(document_count_increase * 0.05, 50),
            'expected_throughput': base_throughput / (1 + (document_count_increase * 0.0005)),
            'scalability_rating': 'Excellent' if document_count_increase * 0.0005 < 0.1 else 'Good' if document_count_increase * 0.0005 < 0.3 else 'Fair'
        }
