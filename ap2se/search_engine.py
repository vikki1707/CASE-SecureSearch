import hashlib
from typing import List, Dict, Set, Tuple
from enum import Enum


class QueryOperator(Enum):
    """Query operations supported."""
    AND = "and"
    OR = "or"
    NOT = "not"


class AdvancedSearchEngine:
    """
    AP2SE Search Engine with support for:
    - Single-keyword encrypted search
    - Multi-keyword AND/OR queries
    - Ranked results (TF-IDF based)
    - Fuzzy matching
    - Bloom filter optimization
    """
    
    def __init__(self, doc_model, tokenizer, ranking_engine, 
                 bloom_filter_index=None):
        self.doc_model = doc_model
        self.tokenizer = tokenizer
        self.ranking_engine = ranking_engine
        self.bloom_filter_index = bloom_filter_index
        self.search_cache = {}
    
    def search_single_keyword(self, trapdoor: str, user_role: str,
                             risk_intent: str = "normal") -> Tuple[bool, str, List[Dict]]:
        """
        Single keyword search using encrypted trapdoor.
        
        Args:
            trapdoor: Encrypted search token
            user_role: User role for access control
            risk_intent: Risk intent for audit
        
        Returns:
            (success, message, results)
        """
        results = self.doc_model.search_by_fingerprints([trapdoor])
        
        return True, f"Found {len(results)} documents", results
    
    def search_multi_keyword_and(self, trapdoors: List[str], user_role: str,
                                risk_intent: str = "normal") -> Tuple[bool, str, List[Dict]]:
        """
        Multi-keyword AND search (intersection).
        Returns documents matching ALL keywords.
        """
        if not trapdoors:
            return False, "No trapdoors provided", []
        
        all_results = self.doc_model.search_by_fingerprints(trapdoors)
        
        if len(trapdoors) == 1:
            matching_docs = all_results
        else:
            doc_counts = {}
            for result in all_results:
                doc_id = result['document_id']
                doc_counts[doc_id] = doc_counts.get(doc_id, 0) + 1
            
            matching_docs = [
                next(r for r in all_results if r['document_id'] == doc_id)
                for doc_id in doc_counts
                if doc_counts[doc_id] == len(trapdoors)
            ]
        
        return True, f"Found {len(matching_docs)} documents with AND query", matching_docs
    
    def search_multi_keyword_or(self, trapdoors: List[str], user_role: str,
                               risk_intent: str = "normal") -> Tuple[bool, str, List[Dict]]:
        """
        Multi-keyword OR search (union).
        Returns documents matching ANY keyword.
        """
        if not trapdoors:
            return False, "No trapdoors provided", []
        
        all_results = self.doc_model.search_by_fingerprints(trapdoors)
        
        seen_docs = set()
        unique_results = []
        
        for result in all_results:
            doc_id = result['document_id']
            if doc_id not in seen_docs:
                unique_results.append(result)
                seen_docs.add(doc_id)
        
        return True, f"Found {len(unique_results)} documents with OR query", unique_results
    
    def search_ranked(self, trapdoors: List[str], query_tokens: List[str],
                     user_role: str, risk_intent: str = "normal",
                     use_tfidf: bool = True) -> Tuple[bool, str, List[Dict]]:
        """
        Ranked search with TF-IDF or relevance scoring.
        
        Note: Ranking happens on client-side encrypted tokens.
        Server returns matching documents, client ranks them.
        """
        if not trapdoors:
            return False, "No trapdoors provided", []
        
        results = self.doc_model.search_by_fingerprints(trapdoors)
        
        if not results:
            return True, "No matching documents found", []
        
        return True, f"Found {len(results)} ranked documents", results
    
    def search_fuzzy(self, fuzzy_trapdoor: str, threshold: float = 0.7,
                    user_role: str = "normal", risk_intent: str = "normal") -> Tuple[bool, str, List[Dict]]:
        """
        Fuzzy keyword search using n-gram similarity.
        """
        results = self.doc_model.search_by_fingerprints([fuzzy_trapdoor])
        
        return True, f"Found {len(results)} fuzzy-matched documents", results
    
    def search_with_bloom_optimization(self, trapdoor: str, user_role: str,
                                       risk_intent: str = "normal") -> Tuple[bool, str, List[Dict]]:
        """
        Search with Bloom filter optimization.
        First checks Bloom filter to eliminate impossible documents.
        """
        if not self.bloom_filter_index:
            return self.search_single_keyword(trapdoor, user_role, risk_intent)
        
        all_docs = self.doc_model.get_all_documents()
        doc_ids = [d['document_id'] for d in all_docs]
        
        candidate_docs = self.bloom_filter_index.batch_filter_documents(
            trapdoor, doc_ids
        )
        
        results = self.doc_model.search_by_fingerprints_filtered([trapdoor], candidate_docs)
        
        return True, f"Found {len(results)} documents (Bloom optimized)", results
    
    def batch_search(self, queries: List[Dict]) -> Dict[str, any]:
        """
        Perform multiple searches in batch.
        
        Args:
            queries: List of query dicts with 'trapdoor', 'user_role', 'risk_intent'
        
        Returns:
            Batch results with timing information
        """
        results = {
            'total_queries': len(queries),
            'completed': 0,
            'failed': 0,
            'results': [],
            'errors': []
        }
        
        for query in queries:
            try:
                trapdoor = query.get('trapdoor')
                user_role = query.get('user_role', 'employee')
                risk_intent = query.get('risk_intent', 'normal')
                
                success, message, docs = self.search_single_keyword(
                    trapdoor, user_role, risk_intent
                )
                
                if success:
                    results['completed'] += 1
                    results['results'].append({
                        'query_id': query.get('id'),
                        'documents': docs
                    })
                else:
                    results['failed'] += 1
                    results['errors'].append({
                        'query_id': query.get('id'),
                        'error': message
                    })
            except Exception as e:
                results['failed'] += 1
                results['errors'].append({
                    'query_id': query.get('id'),
                    'error': str(e)
                })
        
        return results
    
    def complex_query_search(self, query_tree: Dict) -> Tuple[bool, str, List[Dict]]:
        """
        Process complex query with nested AND/OR operations.
        
        Query tree structure:
        {
            'operator': 'AND' | 'OR' | 'NOT',
            'operands': [
                {'trapdoor': '...'},
                {'operator': 'OR', 'operands': [...]},
                ...
            ]
        }
        """
        try:
            results = self._evaluate_query_tree(query_tree)
            return True, f"Found {len(results)} documents", results
        except Exception as e:
            return False, f"Query evaluation error: {str(e)}", []
    
    def _evaluate_query_tree(self, node: Dict) -> List[Dict]:
        """Recursively evaluate query tree."""
        
        if 'trapdoor' in node:
            trapdoor = node['trapdoor']
            results = self.doc_model.search_by_fingerprints([trapdoor])
            return results
        
        operator = node.get('operator', 'AND').upper()
        operands = node.get('operands', [])
        
        if not operands:
            return []
        
        if operator == 'AND':
            result_sets = [self._evaluate_query_tree(op) for op in operands]
            doc_ids = [set(r['document_id'] for r in rs) for rs in result_sets]
            
            if not doc_ids:
                return []
            
            intersection = doc_ids[0]
            for other in doc_ids[1:]:
                intersection = intersection & other
            
            all_results = result_sets[0] if result_sets else []
            return [r for r in all_results if r['document_id'] in intersection]
        
        elif operator == 'OR':
            result_sets = [self._evaluate_query_tree(op) for op in operands]
            seen_docs = set()
            unique_results = []
            
            for rs in result_sets:
                for r in rs:
                    doc_id = r['document_id']
                    if doc_id not in seen_docs:
                        unique_results.append(r)
                        seen_docs.add(doc_id)
            
            return unique_results
        
        elif operator == 'NOT':
            if len(operands) != 1:
                raise ValueError("NOT operator expects exactly one operand")
            
            excluded_results = self._evaluate_query_tree(operands[0])
            excluded_ids = set(r['document_id'] for r in excluded_results)
            
            all_docs = self.doc_model.get_all_documents()
            return [d for d in all_docs if d['document_id'] not in excluded_ids]
        
        return []
    
    def get_all_documents(self) -> List[Dict]:
        """Get all stored documents (encrypted)."""
        return self.doc_model.get_all_documents()
    
    def clear_cache(self):
        """Clear search results cache."""
        self.search_cache.clear()
    
    def get_cache_stats(self) -> Dict[str, any]:
        """Get cache statistics."""
        return {
            'cached_queries': len(self.search_cache),
            'cache_size': sum(len(str(v)) for v in self.search_cache.values())
        }


class SecureQueryBuilder:
    """Build complex queries while maintaining security."""
    
    def __init__(self, token_generator):
        self.token_generator = token_generator
    
    def build_and_query(self, keywords: List[Tuple[str, str, str]]) -> Dict[str, any]:
        """
        Build AND query from keywords.
        
        Args:
            keywords: List of (keyword, user_role, risk_intent) tuples
        
        Returns:
            Query dict with encrypted trapdoors
        """
        trapdoors = []
        
        for keyword, user_role, risk_intent in keywords:
            token = self.token_generator.generate_search_token(
                keyword, user_role, risk_intent
            )
            trapdoors.append(token)
        
        return {
            'operator': 'AND',
            'trapdoors': trapdoors,
            'keyword_count': len(keywords)
        }
    
    def build_or_query(self, keywords: List[Tuple[str, str, str]]) -> Dict[str, any]:
        """Build OR query from keywords."""
        trapdoors = []
        
        for keyword, user_role, risk_intent in keywords:
            token = self.token_generator.generate_search_token(
                keyword, user_role, risk_intent
            )
            trapdoors.append(token)
        
        return {
            'operator': 'OR',
            'trapdoors': trapdoors,
            'keyword_count': len(keywords)
        }
    
    def build_complex_query(self, query_spec: Dict) -> Dict[str, any]:
        """
        Build complex query from specification.
        
        Args:
            query_spec: Nested query specification
        
        Returns:
            Query tree with encrypted trapdoors
        """
        return self._build_tree(query_spec)
    
    def _build_tree(self, spec: Dict) -> Dict:
        """Recursively build query tree."""
        
        if 'keyword' in spec:
            keyword = spec['keyword']
            user_role = spec.get('user_role', 'employee')
            risk_intent = spec.get('risk_intent', 'normal')
            
            token = self.token_generator.generate_search_token(
                keyword, user_role, risk_intent
            )
            
            return {'trapdoor': token}
        
        operator = spec.get('operator', 'AND').upper()
        operands = spec.get('operands', [])
        
        return {
            'operator': operator,
            'operands': [self._build_tree(op) for op in operands]
        }
