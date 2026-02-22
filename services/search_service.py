from crypto.token_utils import TokenValidator


class SecureSearchService:
    """
    Performs role-restricted secure search.
    """

    def __init__(self, token_gen, doc_model):
        self.token_gen = token_gen
        self.doc_model = doc_model

    def generate_search_token(self, keyword, role, intent):
        if not TokenValidator.validate_context(role, intent):
            return False, "Access denied", {}

        token_data = self.token_gen.generate_search_token(keyword, role, intent)
        return True, "Token generated", token_data

    def search(self, index_token, role, intent):
        if not TokenValidator.validate_context(role, intent):
            return False, "Access denied", []

        results = self.doc_model.search(index_token, role, intent)
        return True, f"Found {len(results)} matching documents", results

    def get_search_history(self, limit=50):
        return []


class ContextualSearchEngine:
    """
    OPTIONAL DEMO CLASS
    Used only for demonstrating context-aware tokens.
    Does NOT affect security or search.
    """

    def __init__(self, token_gen):
        self.token_gen = token_gen

    def demonstrate_context_uniqueness(self, keyword):
        contexts = [
            {"role": "employee", "intent": "normal"},
            {"role": "auditor", "intent": "normal"},
            {"role": "admin", "intent": "normal"},
            {"role": "admin", "intent": "high-risk"},
        ]

        tokens = {}
        for ctx in contexts:
            tokens[f"{ctx['role']}_{ctx['intent']}"] = \
                self.token_gen.generate_search_token(
                    keyword, ctx["role"], ctx["intent"]
                )

        return {
            "keyword": keyword,
            "tokens_by_context": tokens,
            "note": "Same keyword produces different tokens per role & intent"
        }