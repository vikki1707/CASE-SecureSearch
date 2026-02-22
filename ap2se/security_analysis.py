import time
from typing import Dict, List, Tuple
from collections import Counter
import math


class FrequencyAttack:
    """
    Simulates frequency analysis attack on encrypted search.
    
    Attack concept:
    - Attacker observes query result counts
    - Matches them to known frequency distributions in plaintext corpus
    - Infers keywords
    
    Mitigation: Result padding, time-bound tokens, query randomization
    """
    
    def __init__(self):
        self.observed_frequencies = {}
        self.attack_log = []
    
    def collect_result_frequency(self, query_hash: str, result_count: int):
        """Simulate attacker observing query result counts."""
        self.observed_frequencies[query_hash] = result_count
    
    def frequency_analysis_attack(self, plaintext_corpus: Dict[str, int],
                                 observed_freqs: Dict[str, int]) -> Dict[str, any]:
        """
        Attempt to match observed frequencies to plaintext corpus.
        
        Args:
            plaintext_corpus: Dict of {keyword: frequency} from plaintext
            observed_freqs: Dict of {query_hash: result_count} from encrypted data
        
        Returns:
            Analysis of attack success
        """
        corpus_freqs = sorted(plaintext_corpus.values(), reverse=True)
        observed_counts = sorted(observed_freqs.values(), reverse=True)
        
        if len(corpus_freqs) < len(observed_counts):
            return {'success': False, 'reason': 'Corpus too small'}
        
        matches = 0
        total_comparisons = 0
        
        for obs_freq in observed_counts:
            if obs_freq in corpus_freqs:
                matches += 1
            total_comparisons += 1
        
        match_rate = matches / total_comparisons if total_comparisons > 0 else 0
        
        attack_result = {
            'attack_name': 'Frequency Analysis',
            'observed_unique_frequencies': len(set(observed_counts)),
            'corpus_unique_frequencies': len(set(corpus_freqs)),
            'matches_found': matches,
            'total_comparisons': total_comparisons,
            'match_rate': match_rate,
            'success': match_rate > 0.5,  # > 50% match is successful
            'vulnerability': 'high' if match_rate > 0.7 else 'medium' if match_rate > 0.5 else 'low',
            'mitigation': 'Result padding, query randomization, time-bound tokens'
        }
        
        self.attack_log.append(attack_result)
        return attack_result
    
    def chi_squared_test(self, plaintext_corpus: Dict[str, int],
                        observed_freqs: Dict[str, int]) -> Dict[str, float]:
        """
        Chi-squared test to measure distribution difference.
        Lower chi-squared = better match (more vulnerable)
        """
        corpus_freqs = list(plaintext_corpus.values())
        observed_counts = list(observed_freqs.values())
        
        if not corpus_freqs or not observed_counts:
            return {'chi_squared': float('inf'), 'vulnerable': False}
        
        observed_dist = Counter(observed_counts)
        expected_dist = Counter(corpus_freqs)
        
        chi_squared = 0
        for value in set(observed_dist.keys()) | set(expected_dist.keys()):
            obs = observed_dist.get(value, 0)
            exp = expected_dist.get(value, 1)
            if exp > 0:
                chi_squared += (obs - exp) ** 2 / exp
        
        return {
            'chi_squared': chi_squared,
            'vulnerable': chi_squared < 50,
            'interpretation': 'Very vulnerable' if chi_squared < 20 else 'Moderately vulnerable' if chi_squared < 50 else 'Resistant'
        }


class KeywordReuseAttack:
    """
    Simulates attack from repeated keyword searches.
    
    Attack concept:
    - Attacker observes same encrypted token used multiple times
    - Infers it's the same keyword
    - Builds relationship graphs
    
    Mitigation: Time-bound tokens, context binding, token randomization
    """
    
    def __init__(self):
        self.token_history = {}
        self.inferred_relationships = []
    
    def record_token_usage(self, token_hash: str, query_context: str, timestamp: float):
        """Record token usage for analysis."""
        if token_hash not in self.token_history:
            self.token_history[token_hash] = []
        
        self.token_history[token_hash].append({
            'context': query_context,
            'timestamp': timestamp
        })
    
    def detect_token_reuse(self) -> Dict[str, any]:
        """Detect reused tokens across different contexts/times."""
        reused_tokens = {}
        
        for token_hash, usages in self.token_history.items():
            if len(usages) > 1:
                reused_tokens[token_hash] = {
                    'usage_count': len(usages),
                    'contexts': set(u['context'] for u in usages),
                    'timestamps': [u['timestamp'] for u in usages],
                    'unique_contexts': len(set(u['context'] for u in usages))
                }
        
        return {
            'total_tokens': len(self.token_history),
            'reused_tokens': len(reused_tokens),
            'reuse_ratio': len(reused_tokens) / len(self.token_history) if self.token_history else 0,
            'reused_token_details': reused_tokens,
            'vulnerability': 'high' if len(reused_tokens) > 0 else 'low',
            'mitigation': 'Time-bound tokens, context binding, nonce randomization'
        }
    
    def infer_keyword_relationships(self, co_occurrence_matrix: Dict[str, List[str]]) -> List[Dict]:
        """Infer keyword relationships from co-occurrence patterns."""
        relationships = []
        
        for token1, co_tokens in co_occurrence_matrix.items():
            for token2 in co_tokens:
                if token1 < token2:
                    relationships.append({
                        'token1': token1,
                        'token2': token2,
                        'co_occurrence_strength': co_tokens.count(token2),
                        'likely_related': co_tokens.count(token2) > 5
                    })
        
        return relationships


class AccessPatternAttack:
    """
    Simulates access pattern inference attack.
    
    Attack concept:
    - Attacker observes which documents are accessed per query
    - Infers content from access patterns
    - Can identify sensitive documents
    
    Mitigation: Padding results, dummy accesses, shuffling order
    """
    
    def __init__(self):
        self.access_patterns = {}
    
    def record_access_pattern(self, query_hash: str, accessed_documents: List[str]):
        """Record which documents accessed per query."""
        self.access_patterns[query_hash] = {
            'documents': accessed_documents,
            'count': len(accessed_documents),
            'access_vector': self._create_access_vector(accessed_documents)
        }
    
    @staticmethod
    def _create_access_vector(doc_list: List[str]) -> Dict[str, int]:
        """Create access frequency vector."""
        vector = {}
        for doc in doc_list:
            vector[doc] = vector.get(doc, 0) + 1
        return vector
    
    def detect_document_clustering(self) -> Dict[str, any]:
        """Detect if certain documents are frequently accessed together."""
        document_co_access = {}
        
        for query_hash, pattern in self.access_patterns.items():
            docs = pattern['documents']
            for i, doc1 in enumerate(docs):
                for doc2 in docs[i+1:]:
                    key = tuple(sorted([doc1, doc2]))
                    document_co_access[key] = document_co_access.get(key, 0) + 1
        
        highly_correlated = {
            k: v for k, v in document_co_access.items()
            if v > 5  # Co-accessed more than 5 times
        }
        
        return {
            'total_patterns': len(self.access_patterns),
            'document_pairs': len(document_co_access),
            'highly_correlated_pairs': len(highly_correlated),
            'correlation_ratio': len(highly_correlated) / len(document_co_access) if document_co_access else 0,
            'vulnerability': 'high' if len(highly_correlated) > 0 else 'low',
            'mitigation': 'Result padding, shuffling, dummy accesses'
        }
    
    def measure_leakage(self) -> Dict[str, float]:
        """Measure information leakage from access patterns."""
        if not self.access_patterns:
            return {}
        
        access_counts = [p['count'] for p in self.access_patterns.values()]
        
        return {
            'avg_documents_per_query': sum(access_counts) / len(access_counts),
            'max_documents_per_query': max(access_counts),
            'min_documents_per_query': min(access_counts),
            'standard_deviation': self._compute_std_dev(access_counts),
            'leakage_score': self._compute_leakage_score(access_counts)
        }
    
    @staticmethod
    def _compute_std_dev(values: List[float]) -> float:
        """Compute standard deviation."""
        if len(values) < 2:
            return 0
        mean = sum(values) / len(values)
        variance = sum((x - mean) ** 2 for x in values) / len(values)
        return math.sqrt(variance)
    
    @staticmethod
    def _compute_leakage_score(access_counts: List[int]) -> float:
        """
        Compute leakage score (0-1).
        Higher score = more leakage.
        """
        if not access_counts or max(access_counts) == 0:
            return 0
        
        unique_counts = len(set(access_counts))
        total_queries = len(access_counts)
        
        return unique_counts / total_queries


class SecurityAssessmentReport:
    """Generate comprehensive security assessment report."""
    
    def __init__(self):
        self.frequency_attack = FrequencyAttack()
        self.reuse_attack = KeywordReuseAttack()
        self.access_attack = AccessPatternAttack()
    
    def run_full_assessment(self, plaintext_corpus: Dict[str, int],
                          encrypted_observations: Dict) -> Dict[str, any]:
        """Run complete security assessment."""
        
        freq_result = self.frequency_attack.frequency_analysis_attack(
            plaintext_corpus,
            encrypted_observations.get('result_counts', {})
        )
        
        reuse_result = self.reuse_attack.detect_token_reuse()
        
        access_result = self.access_attack.detect_document_clustering()
        
        return {
            'assessment_timestamp': time.time(),
            'overall_risk': self._compute_overall_risk(freq_result, reuse_result, access_result),
            'frequency_analysis': freq_result,
            'keyword_reuse': reuse_result,
            'access_pattern': access_result,
            'recommendations': self._generate_recommendations(
                freq_result, reuse_result, access_result
            )
        }
    
    @staticmethod
    def _compute_overall_risk(freq: Dict, reuse: Dict, access: Dict) -> str:
        """Compute overall risk level."""
        vulnerabilities = 0
        
        if freq.get('vulnerability') == 'high':
            vulnerabilities += 1
        if reuse.get('vulnerability') == 'high':
            vulnerabilities += 1
        if access.get('vulnerability') == 'high':
            vulnerabilities += 1
        
        if vulnerabilities >= 2:
            return 'HIGH'
        elif vulnerabilities == 1:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    @staticmethod
    def _generate_recommendations(freq: Dict, reuse: Dict, access: Dict) -> List[str]:
        """Generate mitigation recommendations."""
        recommendations = []
        
        if freq.get('vulnerability') == 'high':
            recommendations.append('Enable result padding (minimum result size 100 documents)')
            recommendations.append('Add query randomization with nonces')
        
        if reuse.get('vulnerability') == 'high':
            recommendations.append('Implement time-bound trapdoors (1-hour expiry)')
            recommendations.append('Use context-aware token binding (role + intent + time)')
        
        if access.get('vulnerability') == 'high':
            recommendations.append('Shuffle result order randomization')
            recommendations.append('Add decoy document accesses')
        
        if not recommendations:
            recommendations.append('Current mitigations appear sufficient')
        
        return recommendations


def run_attack_simulation(plaintext_corpus: Dict[str, int],
                         encrypted_data: Dict[str, int]) -> Dict[str, any]:
    """
    Run complete attack simulation and return security analysis.
    
    This is educational - shows real attacks and why AP2SE mitigates them.
    """
    
    print("\n" + "="*70)
    print("AP2SE SECURITY ANALYSIS - ATTACK SIMULATIONS")
    print("="*70)
    
    report = SecurityAssessmentReport()
    
    print("\n[*] Running frequency analysis attack...")
    freq_attack = report.frequency_attack.frequency_analysis_attack(
        plaintext_corpus, encrypted_data
    )
    print(f"    Vulnerability: {freq_attack.get('vulnerability', 'unknown')}")
    print(f"    Match Rate: {freq_attack.get('match_rate', 0)*100:.1f}%")
    
    print("\n[*] Running keyword reuse analysis...")
    reuse_analysis = report.reuse_attack.detect_token_reuse()
    print(f"    Vulnerability: {reuse_analysis.get('vulnerability', 'unknown')}")
    print(f"    Reuse Ratio: {reuse_analysis.get('reuse_ratio', 0)*100:.1f}%")
    
    print("\n[*] Running access pattern analysis...")
    access_analysis = report.access_attack.detect_document_clustering()
    print(f"    Vulnerability: {access_analysis.get('vulnerability', 'unknown')}")
    print(f"    Correlation Ratio: {access_analysis.get('correlation_ratio', 0)*100:.1f}%")
    
    print("\n" + "="*70)
    
    return {
        'frequency_attack': freq_attack,
        'reuse_analysis': reuse_analysis,
        'access_analysis': access_analysis
    }
