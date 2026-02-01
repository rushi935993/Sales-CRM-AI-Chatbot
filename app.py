from flask import Flask, request, jsonify
from flask_cors import CORS
import traceback
import sys
import os


sys.path.append(os.path.join(os.path.dirname(__file__), 'services'))

app = Flask(__name__)
CORS(app)

@app.route('/api/customer/chat', methods=['POST'])
def chat_endpoint():
    try:
        
        try:
            from main_chatbot_service import generate_bot_response
        except ImportError as e:
            print(f"Import error: {e}")
            return jsonify({
                "error": "Backend service not available",
                "details": str(e)
            }), 500
        
        data = request.get_json()
        message = data.get('message', '')
        conversation_id = data.get('conversation_id')
        
        if not message or message.strip() == "":
            return jsonify({"error": "Empty message"}), 400
        
        print(f"📨 Received message: {message}")
        
        
        result = generate_bot_response(message.strip(), conversation_id)
        
        return jsonify(result), 200
        
    except Exception as e:
        print(f"Error in chat endpoint: {e}")
        print(traceback.format_exc())
        return jsonify({
            "error": "backend_error",
            "message": str(e),
            "details": "Check backend logs for more information"
        }), 500

@app.route('/health')
def health_check():
    return jsonify({"status": "healthy", "service": "chatbot_backend"})

@app.route('/')
def home():
    return jsonify({"message": "Chatbot Backend is running!"})

if __name__ == '__main__':
    print("🚀 Starting Flask server...")
    print("📊 Backend URL: http://localhost:5000")
    print("🔗 Health check: http://localhost:5000/health")
    app.run(host='0.0.0.0', port=5000, debug=True)