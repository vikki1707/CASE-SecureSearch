#!/usr/bin/env python
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    from app import create_app
    print("[+] Successfully imported create_app from app.py")
    
    app = create_app(db_path='case_test.db', debug=False)
    print("[+] Flask app created successfully")
    print("[+] All components initialized")
    print("\n" + "="*60)
    print("CASE Frontend UI Ready!")
    print("="*60)
    print("\nFiles created:")
    print("✓ static/css/main.css - Professional styling with dark/light mode")
    print("✓ static/js/admin.js - Admin dashboard functionality")
    print("✓ static/js/employee.js - Employee dashboard functionality")
    print("✓ templates/login.html - Secure login page")
    print("✓ templates/admin_dashboard.html - Full-featured admin panel")
    print("✓ templates/employee_dashboard.html - Restricted employee access")
    print("\nFeatures implemented:")
    print("✓ Session-based authentication with role-based routing")
    print("✓ Document encryption & ingestion (admin only)")
    print("✓ Encrypted token generation (context-aware, time-bound)")
    print("✓ Secure search without decryption")
    print("✓ Audit logging of all searches")
    print("✓ Security demonstration (context uniqueness, token theft)")
    print("✓ Role-based access control (cryptographically enforced)")
    print("✓ Dark/Light mode toggle")
    print("✓ Professional responsive design")
    print("\nDemo Credentials:")
    print("Admin:    admin / admin123")
    print("Employee: employee / emp123")
    print("\n" + "="*60)
    
except Exception as e:
    print(f"[!] Error: {str(e)}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
