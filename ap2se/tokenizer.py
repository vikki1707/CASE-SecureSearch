import re
import math
from typing import List, Dict, Set, Tuple
from collections import Counter


class AdvancedTokenizer:
    """
    AP2SE tokenizer with support for:
    - N-gram generation (unigrams, bigrams, trigrams)
    - Text normalization
    - Stop word filtering
    - TF-IDF computation
    """
    
    STOP_WORDS = {
        'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
        'of', 'with', 'by', 'from', 'up', 'about', 'into', 'through', 'is',
        'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had',
        'do', 'does', 'did', 'will', 'would', 'should', 'could', 'may', 'might',
        'i', 'you', 'he', 'she', 'it', 'we', 'they', 'this', 'that', 'these',
        'those', 'my', 'your', 'his', 'her', 'its', 'our', 'their'
    }
    
    def __init__(self, min_word_length: int = 3):
        self.min_word_length = min_word_length
        self.document_frequency = Counter()
        self.total_docs = 0
    
    def normalize_text(self, text: str) -> str:
        """Normalize text for tokenization."""
        text = text.lower().strip()
        text = re.sub(r'[^\w\s]', ' ', text)
        text = re.sub(r'\s+', ' ', text)
        return text
    
    def tokenize_words(self, text: str) -> List[str]:
        """Extract and filter words from text."""
        normalized = self.normalize_text(text)
        words = normalized.split()
        
        tokens = [
            w for w in words
            if len(w) >= self.min_word_length and w not in self.STOP_WORDS
        ]
        
        return list(dict.fromkeys(tokens))
    
    def generate_ngrams(self, text: str, n: int = 2) -> List[str]:
        """Generate n-grams from text (default: bigrams)."""
        normalized = self.normalize_text(text)
        text_clean = ''.join(normalized.split())
        
        if len(text_clean) < n:
            return [text_clean] if text_clean else []
        
        ngrams = [text_clean[i:i+n] for i in range(len(text_clean) - n + 1)]
        return ngrams
    
    def get_all_ngrams(self, text: str) -> Dict[str, List[str]]:
        """Get unigrams, bigrams, and trigrams."""
        words = self.tokenize_words(text)
        
        return {
            'unigrams': words,
            'bigrams': self.generate_ngrams(text, n=2),
            'trigrams': self.generate_ngrams(text, n=3),
            'keywords': words
        }
    
    def compute_term_frequency(self, tokens: List[str]) -> Dict[str, float]:
        """Compute TF (Term Frequency) for tokens."""
        if not tokens:
            return {}
        
        counter = Counter(tokens)
        total = len(tokens)
        
        return {token: count / total for token, count in counter.items()}
    
    def update_document_frequency(self, unique_tokens: Set[str], doc_count: int = 1):
        """Update document frequency for IDF calculation."""
        for token in unique_tokens:
            self.document_frequency[token] += doc_count
        self.total_docs += doc_count
    
    def compute_idf(self, token: str) -> float:
        """Compute IDF (Inverse Document Frequency)."""
        if self.total_docs == 0:
            return 0
        
        df = self.document_frequency.get(token, 1)
        return math.log(self.total_docs / df) if df > 0 else 0
    
    def compute_tfidf(self, tokens: List[str], use_log: bool = True) -> Dict[str, float]:
        """Compute TF-IDF scores for tokens."""
        tf_scores = self.compute_term_frequency(tokens)
        
        tfidf_scores = {}
        for token, tf in tf_scores.items():
            idf = self.compute_idf(token)
            tfidf = tf * idf
            
            if use_log:
                tfidf = math.log(1 + tfidf)
            
            tfidf_scores[token] = tfidf
        
        return tfidf_scores
    
    def get_top_keywords(self, text: str, top_n: int = 10, 
                        use_tfidf: bool = True) -> List[Tuple[str, float]]:
        """Get top N keywords by frequency or TF-IDF."""
        tokens = self.tokenize_words(text)
        
        if use_tfidf:
            scores = self.compute_tfidf(tokens)
        else:
            scores = self.compute_term_frequency(tokens)
        
        sorted_keywords = sorted(scores.items(), key=lambda x: x[1], reverse=True)
        return sorted_keywords[:top_n]
    
    def tokenize_for_search(self, text: str) -> Dict[str, any]:
        """Complete tokenization for search indexing."""
        words = self.tokenize_words(text)
        
        return {
            'words': words,
            'unigrams': words,
            'bigrams': self.generate_ngrams(text, n=2),
            'trigrams': self.generate_ngrams(text, n=3),
            'unique_words': len(set(words)),
            'total_words': len(words),
            'tfidf_scores': self.compute_tfidf(words)
        }
    
    def batch_update_frequencies(self, documents: List[str]):
        """Update document frequencies from a batch of documents."""
        for doc in documents:
            unique_tokens = set(self.tokenize_words(doc))
            self.update_document_frequency(unique_tokens)


class FuzzyMatcher:
    """Fuzzy matching using n-gram similarity."""
    
    def __init__(self, threshold: float = 0.7):
        self.threshold = threshold
    
    def get_ngrams(self, text: str, n: int = 2) -> Set[str]:
        """Extract n-grams from text."""
        text = text.lower().replace(' ', '')
        return set(text[i:i+n] for i in range(len(text) - n + 1))
    
    def jaccard_similarity(self, set1: Set[str], set2: Set[str]) -> float:
        """Compute Jaccard similarity between two sets."""
        if not set1 or not set2:
            return 0.0
        
        intersection = len(set1 & set2)
        union = len(set1 | set2)
        
        return intersection / union if union > 0 else 0
    
    def similarity(self, text1: str, text2: str, n: int = 2) -> float:
        """Compute n-gram based similarity."""
        ngrams1 = self.get_ngrams(text1, n)
        ngrams2 = self.get_ngrams(text2, n)
        return self.jaccard_similarity(ngrams1, ngrams2)
    
    def find_similar(self, query: str, candidates: List[str], 
                    n: int = 2) -> List[Tuple[str, float]]:
        """Find candidates similar to query."""
        query_ngrams = self.get_ngrams(query, n)
        
        results = []
        for candidate in candidates:
            candidate_ngrams = self.get_ngrams(candidate, n)
            sim = self.jaccard_similarity(query_ngrams, candidate_ngrams)
            
            if sim >= self.threshold:
                results.append((candidate, sim))
        
        return sorted(results, key=lambda x: x[1], reverse=True)
    
    def is_fuzzy_match(self, text1: str, text2: str, n: int = 2) -> bool:
        """Check if two texts are fuzzy matches."""
        return self.similarity(text1, text2, n) >= self.threshold


class RankingEngine:
    """Rank search results using TF-IDF and other scoring."""
    
    def __init__(self):
        self.tokenizer = AdvancedTokenizer()
    
    def rank_by_tfidf(self, query_tokens: List[str], 
                      document_tokens_list: List[List[str]]) -> List[float]:
        """Rank documents by TF-IDF similarity."""
        query_tfidf = self.tokenizer.compute_tfidf(query_tokens)
        
        scores = []
        for doc_tokens in document_tokens_list:
            doc_tfidf = self.tokenizer.compute_tfidf(doc_tokens)
            
            score = 0
            for term, tf_idf_q in query_tfidf.items():
                if term in doc_tfidf:
                    score += tf_idf_q * doc_tfidf[term]
            
            scores.append(score)
        
        return scores
    
    def rank_by_relevance(self, query_tokens: List[str],
                         document_tokens_list: List[List[str]]) -> List[float]:
        """Rank by number of matching terms."""
        scores = []
        for doc_tokens in document_tokens_list:
            doc_set = set(doc_tokens)
            matches = sum(1 for token in query_tokens if token in doc_set)
            score = matches / len(query_tokens) if query_tokens else 0
            scores.append(score)
        
        return scores
    
    def combined_ranking(self, query_tokens: List[str],
                        document_tokens_list: List[List[str]],
                        weights: Dict[str, float] = None) -> List[float]:
        """Combined ranking using multiple metrics."""
        if weights is None:
            weights = {'tfidf': 0.6, 'relevance': 0.4}
        
        tfidf_scores = self.rank_by_tfidf(query_tokens, document_tokens_list)
        relevance_scores = self.rank_by_relevance(query_tokens, document_tokens_list)
        
        max_tfidf = max(tfidf_scores) if tfidf_scores else 1
        max_rel = max(relevance_scores) if relevance_scores else 1
        
        normalized_tfidf = [s / max_tfidf if max_tfidf > 0 else 0 for s in tfidf_scores]
        normalized_rel = [s / max_rel if max_rel > 0 else 0 for s in relevance_scores]
        
        combined = [
            weights['tfidf'] * tfidf + weights['relevance'] * rel
            for tfidf, rel in zip(normalized_tfidf, normalized_rel)
        ]
        
        return combined
