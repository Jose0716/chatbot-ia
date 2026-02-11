# API pública del chatbot: consume Ollama vía REST (sin SDK)
import uuid
from flask import Flask, request, jsonify
from flask_cors import CORS

from api.config import CORS_ORIGINS, OLLAMA_MODEL
from api.db_utils import get_usuario_por_cedula, get_contexto_faq, get_suggestions
from api.ollama_rest import chat as ollama_chat

app = Flask(__name__)
CORS(app, origins=CORS_ORIGINS)

# Sesiones: session_id -> { "usuario": {...}, "history": [messages] }
sessions: dict[str, dict] = {}


def build_system_prompt(usuario: dict) -> str:
    contexto_faq = get_contexto_faq()
    return (
        f"Eres un asistente virtual universitario. Ayudas al estudiante {usuario['nombre_completo']} del programa {usuario['programa']}. "
        "Responde de forma clara, amable y concisa. Si la pregunta está relacionada con temas institucionales, usa esta información cuando sea útil:\n\n"
        f"{contexto_faq}\n\n"
        "Responde siempre en el mismo idioma en que te escriba el estudiante."
    )


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok funcionando ", "model": OLLAMA_MODEL})


@app.route("/api/auth", methods=["GET"])
def auth_info():
    """Si abres /api/auth en el navegador: indica que debe usarse POST."""
    return jsonify({
        "error": "Method Not Allowed",
        "message": "Este endpoint solo acepta POST. Envía un JSON con tu cédula.",
        "ejemplo": "POST /api/auth con body: {\"cedula\": \"123\"}",
        "uso_powershell": '$body = \'{"cedula":"123"}\'; Invoke-RestMethod -Uri "http://localhost:5000/api/auth" -Method Post -Body $body -ContentType "application/json"',
    }), 405


@app.route("/api/auth", methods=["POST"])
def auth():
    """Valida cédula y devuelve usuario + session_id para usar en /api/chat."""
    data = request.get_json() or {}
    cedula = (data.get("cedula") or "").strip()
    if not cedula:
        return jsonify({"ok": False, "error": "Falta cedula"}), 400

    usuario = get_usuario_por_cedula(cedula)
    if not usuario:
        return jsonify({"ok": False, "error": "Estudiante no registrado"}), 401

    session_id = str(uuid.uuid4())
    system_content = build_system_prompt(usuario)
    sessions[session_id] = {
        "usuario": usuario,
        "history": [{"role": "system", "content": system_content}],
    }
    return jsonify({
        "ok": True,
        "session_id": session_id,
        "usuario": {
            "cedula": usuario["cedula"],
            "nombre_completo": usuario["nombre_completo"],
            "celular": usuario.get("celular"),
            "correo_electronico": usuario.get("correo_electronico"),
            "programa": usuario.get("programa"),
        },
    })


@app.route("/api/chat", methods=["GET"])
def chat_info():
    """Si abres /api/chat en el navegador: indica que debe usarse POST."""
    return jsonify({
        "error": "Method Not Allowed",
        "message": "Este endpoint solo acepta POST. Necesitas session_id (de /api/auth) y message.",
        "ejemplo": "POST /api/chat con body: {\"session_id\": \"...\", \"message\": \"Hola\"}",
    }), 405


@app.route("/api/chat", methods=["POST"])
def chat_route():
    """Envía un mensaje y devuelve la respuesta del asistente (Ollama vía REST)."""
    data = request.get_json() or {}
    session_id = (data.get("session_id") or "").strip()
    message = (data.get("message") or "").strip()

    if not session_id:
        return jsonify({"ok": False, "error": "Falta session_id"}), 400
    if not message:
        return jsonify({"ok": False, "error": "Falta message"}), 400

    session = sessions.get(session_id)
    if not session:
        return jsonify({"ok": False, "error": "Sesión inválida o expirada"}), 401

    history = session["history"]
    # Agregar mensaje del usuario al historial
    history.append({"role": "user", "content": message})

    # Limitar historial a los últimos 6 mensajes + system
    MAX_MESSAGES = 7
    if len(history) > MAX_MESSAGES:
        history[:] = [history[0]] + history[-(MAX_MESSAGES-1):]

    try:
        reply = ollama_chat(history, stream=False)
    except RuntimeError as e:
        history.pop()
        return jsonify({"ok": False, "error": str(e)}), 503

    if reply:
        history.append({"role": "assistant", "content": reply})

    return jsonify({
        "ok": True,
        "reply": reply or "",
    })


@app.route("/api/suggestions", methods=["GET"])
def suggestions():
    """Devuelve la lista de preguntas sugeridas (menú)."""
    items = get_suggestions()
    return jsonify({
        "ok": True,
        "suggestions": [{"id": p["id"], "contenido": p["contenido"]} for p in items],
    })


if __name__ == "__main__":
    from api.config import API_HOST, API_PORT
    app.run(host=API_HOST, port=API_PORT, debug=True)


