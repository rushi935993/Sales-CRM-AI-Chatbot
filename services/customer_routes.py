from flask import Blueprint, request, jsonify
from services.main_chatbot_service import generate_bot_response
import traceback

customer_bp = Blueprint("customer_bp", __name__, url_prefix="/api/customer")

@customer_bp.route("/chat", methods=["POST"])

def chat():
    try:
        data = request.get_json(force=True, silent=True) or {}
        msg = data.get("message")
        conv_id = data.get("conversation_id")

        if not msg:
            return jsonify({"error": "Message is required"}), 400

        
        from services.main_chatbot_service import save_message, generate_bot_reply
        conv_id = save_message(conv_id, "customer", msg)

        result = generate_bot_reply(msg, conv_id)

        reply = result.get("reply", "I'm not sure how to respond.")
        stage = result.get("stage", None)

        save_message(conv_id, "bot", reply)

        return jsonify({
            "conversation_id": conv_id,
            "reply": reply,
            "stage": stage,
        }), 200

    except Exception as e:
        return jsonify({
            "error": "backend_crash",
            "details": str(e)
        }), 500
