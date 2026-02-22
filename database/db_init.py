import os
from database.models import SecureDocument


class DatabaseManager:
    """Manages database initialization and configuration."""
    
    def __init__(self, db_path: str = 'case_secure.db'):
        self.db_path = db_path
        self.doc_model = SecureDocument(db_path)
    
    def initialize(self):
        """Initialize database with all required tables."""
        print(f"Initializing database at {self.db_path}...")
        self.doc_model.create_tables()
        print("Database initialized successfully")
    
    def reset(self):
        """Reset database (for testing/demo purposes)."""
        if os.path.exists(self.db_path):
            os.remove(self.db_path)
            print(f"Database reset: {self.db_path} deleted")
        self.initialize()
    
    def get_document_model(self) -> SecureDocument:
        """Get the document model instance."""
        return self.doc_model
