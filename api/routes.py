from flask import Blueprint, request, jsonify
from crypto.token_utils import TokenValidator

api = Blueprint("api", __name__)


def register_routes(app, ingest_service, search_service, _):

    @api.route("/ingest", methods=["POST"])
    def ingest():
        try:
            d = request.get_json()
            
            if not d:
                return jsonify({
                    "success": False,
                    "message": "Request body cannot be empty"
                }), 400
            
            if "text" in d:
                return jsonify({
                    "success": False,
                    "message": "SECURITY ERROR: Plaintext data detected in request. Use client-side encryption. Do not send plaintext."
                }), 403
            
            if "encrypted_content" not in d or "iv" not in d or "keyword_tokens" not in d:
                return jsonify({
                    "success": False,
                    "message": "Missing required encrypted fields: encrypted_content, iv, keyword_tokens"
                }), 400
            
            allowed_roles = d.get("allowed_roles", None)
            if not allowed_roles:
                allowed_roles = [d.get("role", "default")]
            
            success, message, result = ingest_service.ingest_document_encrypted(
                encrypted_content=d["encrypted_content"],
                iv=d["iv"],
                keyword_tokens=d["keyword_tokens"],
                role=d.get("role", "default"),
                intent=d.get("intent", "normal"),
                allowed_roles=allowed_roles
            )
            
            response_code = 200 if success else 400
            return jsonify({
                "success": success,
                "message": message,
                "doc_id": result.get("document_id") if success else None,
                "keywords_count": result.get("keywords_count", 0),
                "fingerprints_count": result.get("fingerprints_count", 0)
            }), response_code
        except Exception as e:
            print(f"[Ingest Error] {str(e)}")
            return jsonify({
                "success": False,
                "message": f"Server error: {str(e)}"
            }), 500

    @api.route("/token/generate", methods=["POST"])
    def token():
        try:
            d = request.get_json()
            
            if not d or "keyword" not in d or "user_role" not in d:
                return jsonify({
                    "success": False,
                    "message": "Missing required fields: keyword, user_role"
                }), 400
            
            user_role = d.get("user_role", "default")
            token_owner_role = d.get("token_owner_role", user_role)
            risk_intent = d.get("risk_intent", "normal")
            
            if user_role == "employee" and token_owner_role == "admin":
                return jsonify({
                    "success": False,
                    "message": "Employees cannot create admin-level tokens"
                }), 403
            
            ok, msg, t = search_service.generate_search_token(
                d["keyword"], token_owner_role, risk_intent
            )
            
            response_code = 200 if ok else 400
            return jsonify({"success": ok, "message": msg, **t}), response_code
        except Exception as e:
            print(f"[Token Generation Error] {str(e)}")
            return jsonify({
                "success": False,
                "message": f"Server error: {str(e)}"
            }), 500

    @api.route("/search", methods=["POST"])
    def search():
        try:
            d = request.get_json()
            
            if not d or "search_token" not in d or "index_token" not in d:
                return jsonify({
                    "success": False,
                    "message": "Missing required fields: search_token, index_token"
                }), 400

            if not TokenValidator.validate_search_token(d["search_token"]):
                return jsonify({"success": False, "message": "Invalid or expired token"}), 403

            ok, msg, res = search_service.search(
                d["index_token"], d.get("user_role", "default"), d.get("risk_intent", "normal")
            )
            return jsonify({
                "success": ok,
                "message": msg,
                "results_count": len(res) if res else 0,
                "documents": res or []
            }), (200 if ok else 400)
        except Exception as e:
            print(f"[Search Error] {str(e)}")
            return jsonify({
                "success": False,
                "message": f"Server error: {str(e)}"
            }), 500

    app.register_blueprint(api)