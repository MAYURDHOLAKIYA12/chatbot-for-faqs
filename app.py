import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from model import faq_model

app = Flask(__name__)
# Enable CORS for all routes to facilitate communication from the Vite development server
CORS(app)

@app.route("/health", methods=["GET"])
def health_check():
    """
    Checks the status of the server, whether the SentenceTransformer is loaded,
    and returns the count of FAQs loaded.
    """
    try:
        faq_count = len(faq_model.get_all_faqs())
        model_loaded = faq_model.model is not None
        
        return jsonify({
            "status": "healthy",
            "model_loaded": model_loaded,
            "faq_count": faq_count
        }), 200
    except Exception as e:
        return jsonify({
            "status": "unhealthy",
            "error": str(e)
        }), 500

@app.route("/chat", methods=["POST"])
def chat():
    """
    Processes a chat query from a student.
    Matches the question against the database using semantic vectors and returns details.
    """
    try:
        data = request.get_json() or {}
        user_message = data.get("message", "").strip()
        
        if not user_message:
            return jsonify({"error": "Message body is empty or missing"}), 400
        
        # Query the model for the closest response (default similarity threshold is 0.5)
        response_data = faq_model.get_answer(user_message, threshold=0.5)
        
        # Add a UTC ISO timestamp for frontend auditing
        response_data["timestamp"] = datetime.datetime.utcnow().isoformat() + "Z"
        
        return jsonify(response_data), 200
    except Exception as e:
        return jsonify({"error": f"Internal server error: {str(e)}"}), 500

@app.route("/faqs", methods=["GET"])
def get_faqs():
    """
    Retrieves all stored FAQs in the system.
    """
    try:
        faqs = faq_model.get_all_faqs()
        return jsonify({
            "faqs": faqs,
            "total": len(faqs)
        }), 200
    except Exception as e:
        return jsonify({"error": f"Failed to retrieve FAQs: {str(e)}"}), 500

@app.route("/faqs", methods=["POST"])
def add_new_faq():
    """
    Creates a new FAQ database record.
    """
    try:
        data = request.get_json() or {}
        question = data.get("question", "").strip()
        answer = data.get("answer", "").strip()
        category = data.get("category", "General").strip()
        
        if not question or not answer:
            return jsonify({"error": "Both question and answer fields are required"}), 400
            
        new_faq = faq_model.add_faq(question, answer, category)
        return jsonify({
            "message": "FAQ added successfully",
            "faq": new_faq
        }), 201
    except Exception as e:
        return jsonify({"error": f"Failed to create FAQ: {str(e)}"}), 500

@app.route("/faqs/<int:faq_id>", methods=["PUT"])
def update_faq(faq_id):
    """
    Updates an existing FAQ entry.
    """
    try:
        data = request.get_json() or {}
        question = data.get("question", "").strip()
        answer = data.get("answer", "").strip()
        category = data.get("category", "General").strip()
        
        if not question or not answer:
            return jsonify({"error": "Both question and answer fields are required"}), 400
            
        success = faq_model.update_faq(faq_id, question, answer, category)
        if success:
            return jsonify({
                "message": "FAQ updated successfully",
                "faq": {
                    "id": faq_id,
                    "question": question,
                    "answer": answer,
                    "category": category
                }
            }), 200
        else:
            return jsonify({"error": f"FAQ with ID {faq_id} not found"}), 404
    except Exception as e:
        return jsonify({"error": f"Failed to update FAQ: {str(e)}"}), 500

@app.route("/faqs/<int:faq_id>", methods=["DELETE"])
def delete_faq(faq_id):
    """
    Deletes an FAQ entry by its ID.
    """
    try:
        success = faq_model.delete_faq(faq_id)
        if success:
            return jsonify({"message": f"FAQ with ID {faq_id} deleted successfully"}), 200
        else:
            return jsonify({"error": f"FAQ with ID {faq_id} not found"}), 404
    except Exception as e:
        return jsonify({"error": f"Failed to delete FAQ: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
