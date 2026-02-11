# Configuración para la API pública del chatbot (Ollama vía REST)
import os

# Ollama REST API (donde corre ollama serve)
OLLAMA_BASE_URL = os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3.2")  # Asegúrate de que este modelo exista en tu Ollama local

# MySQL (misma base que chatbot2.py)
DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", "pass"),
    "database": os.environ.get("DB_NAME", "chatbotsql"),
}

# CORS: orígenes permitidos para consumir la API desde el navegador
CORS_ORIGINS = os.environ.get("CORS_ORIGINS", "*").split(",")

# Host/puerto del servidor
API_HOST = os.environ.get("API_HOST", "0.0.0.0")
API_PORT = int(os.environ.get("API_PORT", "5000"))
