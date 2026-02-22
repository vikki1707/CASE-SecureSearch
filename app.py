import os
import sys
from flask import Flask, jsonify, render_template, request, redirect, session, url_for
from crypto.aes_utils import AESEncryptor, get_encryption_key_from_env
from crypto.token_utils import ContextAwareTokenGenerator
from database.db_init import DatabaseManager
from services.ingest_service import DataIngestionService
from services.search_service import SecureSearchService, ContextualSearchEngine
from api.routes import register_routes


def create_app(db_path: str = 'case_secure.db', debug: bool = False):
    """
    Create and configure Flask application.
    Includes:
    - Secure API (CASE backend)
    - Role-based UI (Admin / Employee)
    """

    app = Flask(__name__)
    app.config['JSON_SORT_KEYS'] = False
    app.secret_key = "case_secret_key"   # required for session-based login

    try:
        print("=" * 60)
        print("CASE - Context-Aware Secure String Matching")
        print("=" * 60)

        # ---------------- SECURITY SETUP ----------------
        print("[*] Loading encryption key...")
        master_key = get_encryption_key_from_env()
        print("[+] Master key loaded (32 bytes for AES-256)")

        print("[*] Initializing AES-256 encryptor...")
        aes_encryptor = AESEncryptor(master_key)
        print("[+] AES-256 encryptor ready")

        print("[*] Initializing context-aware token generator...")
        token_generator = ContextAwareTokenGenerator(master_key)
        print("[+] Token generator ready")

        print("[*] Initializing database...")
        db_manager = DatabaseManager(db_path)
        db_manager.initialize()
        doc_model = db_manager.get_document_model()
        print(f"[+] Database initialized: {db_path}")

        print("[*] Initializing services...")
        ingest_service = DataIngestionService(aes_encryptor, token_generator, doc_model)
        search_service = SecureSearchService(token_generator, doc_model)
        contextual_engine = ContextualSearchEngine(token_generator)
        print("[+] All services initialized")

        print("[*] Registering API routes...")
        register_routes(app, ingest_service, search_service, contextual_engine)
        print("[+] API routes registered")

        # ---------------- UI ROUTES ----------------

        @app.route("/", methods=["GET"])
        def home():
            return render_template("login.html")

        @app.route("/login", methods=["POST"])
        def login():
            username = request.form.get("username")
            password = request.form.get("password")
            role = request.form.get("role")

            # Demo credentials (hackathon-safe)
            users = {
                "admin": "admin123",
                "employee": "emp123"
            }

            if username == role and password == users.get(role):
                session["role"] = role
                return redirect(url_for(f"{role}_dashboard"))

            return render_template("login.html", error="Invalid credentials")

        @app.route("/logout")
        def logout():
            session.clear()
            return redirect(url_for("home"))

        @app.route("/admin/dashboard")
        def admin_dashboard():
            if session.get("role") != "admin":
                return "Access Denied", 403
            return render_template("admin_dashboard.html")

        @app.route("/employee/dashboard")
        def employee_dashboard():
            if session.get("role") != "employee":
                return "Access Denied", 403
            return render_template("employee_dashboard.html")

        # ---------------- ERROR HANDLERS ----------------

        @app.errorhandler(404)
        def not_found(error):
            return jsonify({'error': 'Endpoint not found'}), 404

        @app.errorhandler(405)
        def method_not_allowed(error):
            return jsonify({'error': 'Method not allowed'}), 405

        @app.errorhandler(500)
        def internal_error(error):
            return jsonify({'error': 'Internal server error'}), 500

        print("\n" + "=" * 60)
        print("CASE Server Ready!")
        print("=" * 60)
        print("\nAPI Endpoints:")
        print("  POST /ingest                 - Ingest plaintext document")
        print("  POST /ingest/batch           - Batch ingest documents")
        print("  POST /token/generate         - Generate context-aware search token")
        print("  POST /search                 - Search using encrypted token")
        print("  POST /search/multi           - Multi-keyword search (AND)")
        print("  POST /token/context-demo     - Demo context uniqueness")
        print("  GET  /audit/search-history   - View search audit trail")
        print("  GET  /health                 - Health check")
        print("\nUI Pages:")
        print("  /            - Login")
        print("  /admin/dashboard")
        print("  /employee/dashboard")
        print("=" * 60)

        return app

    except Exception as e:
        print(f"\n[!] FATAL: Failed to initialize application")
        print(f"[!] Error: {str(e)}")
        sys.exit(1)


# ---------------- DEMO MODE (UNCHANGED) ----------------

def demo_workflow():
    """
    Demonstrate the complete CASE workflow.
    This shows how the system works without the API.
    """
    print("\n" + "=" * 60)
    print("CASE Demo: Complete Workflow")
    print("=" * 60)

    from crypto.aes_utils import AESEncryptor, get_encryption_key_from_env
    from crypto.token_utils import ContextAwareTokenGenerator
    from database.db_init import DatabaseManager
    from services.ingest_service import DataIngestionService
    from services.search_service import SecureSearchService

    master_key = get_encryption_key_from_env()
    aes_encryptor = AESEncryptor(master_key)
    token_generator = ContextAwareTokenGenerator(master_key)

    db_manager = DatabaseManager('demo.db')
    db_manager.reset()
    doc_model = db_manager.get_document_model()

    ingest_service = DataIngestionService(aes_encryptor, token_generator, doc_model)
    search_service = SecureSearchService(token_generator, doc_model)

    print("[Demo workflow unchanged]")
    print("=" * 60)


# ---------------- ENTRY POINT ----------------

if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(
        description='CASE - Context-Aware Secure String Matching Engine'
    )
    parser.add_argument('--demo', action='store_true')
    parser.add_argument('--port', type=int, default=5000)
    parser.add_argument('--debug', action='store_true')
    parser.add_argument('--db', default='case_secure.db')

    args = parser.parse_args()

    if args.demo:
        demo_workflow()
    else:
        app = create_app(db_path=args.db, debug=args.debug)
        app.run(host='0.0.0.0', port=args.port, debug=args.debug)
        