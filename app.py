import logging
import time
from pathlib import Path

from flask import Flask, jsonify, request, abort
from werkzeug.exceptions import BadRequest, InternalServerError

# dotenv usage removed – configuration is now hard‑coded in config.py

# ----------------------------------------------------------------------
# Application configuration & logging
# ----------------------------------------------------------------------
from config import LOG_PATH

# Ensure log directory exists
Path(LOG_PATH).parent.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s %(message)s",
    handlers=[
        logging.FileHandler(LOG_PATH, encoding="utf-8"),
        logging.StreamHandler(),
    ],
)

logger = logging.getLogger(__name__)

# ----------------------------------------------------------------------
# Flask app creation
# ----------------------------------------------------------------------
app = Flask(__name__)

# Explicitly disable debug mode; can be overridden via FLASK_DEBUG env var for dev only
app.config["DEBUG"] = False

# ----------------------------------------------------------------------
# Import chatbot utilities (model is loaded once)
# ----------------------------------------------------------------------
from chatbot import load_model, ask, health_check

# Load the model at startup; keep the returned instance global
_model_instance = load_model()

# ----------------------------------------------------------------------
# Helper utilities
# ----------------------------------------------------------------------
def _json_error(message: str, status_code: int):
    """Return a JSON error payload and abort the request."""
    response = jsonify({"error": message})
    response.status_code = status_code
    abort(response)

# ----------------------------------------------------------------------
# Routes
# ----------------------------------------------------------------------
@app.route("/", methods=["GET"])
def index():
    """Health endpoint confirming the service is up."""
    return jsonify({"message": "AI Chatbot Running"}), 200


@app.route("/health", methods=["GET"])
def health():
    """Simple health‑check endpoint."""
    # Delegates to chatbot health_check for future extensibility
    return jsonify({"status": health_check()}), 200


@app.route("/chat", methods=["POST"])
def chat():
    """Accept a user message, forward to the model, and respond."""
    start = time.time()

    if not request.is_json:
        _json_error("Invalid JSON payload", 400)

    payload = request.get_json(silent=True)
    if not payload or "message" not in payload:
        _json_error("Missing required field: 'message'", 400)

    user_message = payload["message"]
    if not isinstance(user_message, str) or not user_message.strip():
        _json_error("Field 'message' must be a non‑empty string", 400)

    try:
        # Ask the globally loaded model
        response_text = ask(_model_instance, user_message)
    except Exception as exc:  # Catch model‑specific errors
        logger.exception("Model inference failed")
        _json_error(f"Model error: {str(exc)}", 500)

    # Log request/response timing
    elapsed = time.time() - start
    logger.info(
        "Processed /chat request in %.3f s – user: %s – response length: %d",
        elapsed,
        user_message[:50],
        len(response_text),
    )

    return jsonify({"response": response_text}), 200

# ----------------------------------------------------------------------
# Global error handlers (ensure JSON output)
# ----------------------------------------------------------------------
@app.errorhandler(400)
@app.errorhandler(BadRequest)
def handle_400(error):
    logger.warning("Bad request: %s", error)
    return jsonify({"error": "Bad request"}), 400


@app.errorhandler(500)
@app.errorhandler(InternalServerError)
def handle_500(error):
    logger.error("Internal server error: %s", error)
    return jsonify({"error": "Internal server error"}), 500

# ----------------------------------------------------------------------
# Application entry point
# ----------------------------------------------------------------------
if __name__ == "__main__":
    # The host/port can be overridden via environment variables if needed
    app.run(host="0.0.0.0", port=5000)
