# Consumo de Ollama vía REST (sin SDK)
import json
import requests
from api.config import OLLAMA_BASE_URL, OLLAMA_MODEL

CHAT_URL = f"{OLLAMA_BASE_URL.rstrip('/')}/api/chat"

def chat(messages: list[dict], stream: bool = False) -> str | None:
    """
    Envía el historial de mensajes a Ollama y devuelve el contenido de la respuesta.
    messages: [ {"role": "user"|"assistant"|"system", "content": "..."}, ... ]
    """
    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "stream": stream,
    }
    try:
        if stream:
            r = requests.post(CHAT_URL, json=payload, stream=True, timeout=120)
            r.raise_for_status()
            full = ""
            for line in r.iter_lines():
                if not line:
                    continue
                # Ollama stream: JSON lines, cada uno con "message": {"content": "..."}
                try:
                    data = json.loads(line)
                    part = data.get("message", {}).get("content") or ""
                    full += part
                except json.JSONDecodeError:
                    pass
            return full or None
        else:
            r = requests.post(CHAT_URL, json=payload, timeout=120)
            r.raise_for_status()
            data = r.json()
            return (data.get("message") or {}).get("content")
    except requests.RequestException as e:
        raise RuntimeError(f"Ollama no disponible: {e}") from e
