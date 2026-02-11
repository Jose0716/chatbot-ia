# Utilidades de base de datos (compatibles con chatbot2.py)
import mysql.connector
from api.config import DB_CONFIG

def get_connection():
    return mysql.connector.connect(**DB_CONFIG)

def get_usuario_por_cedula(cedula: str) -> dict | None:
    """Devuelve el usuario si existe, None si no."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT * FROM usuarios WHERE cedula = %s", (cedula.strip(),))
        return cur.fetchone()
    finally:
        conn.close()

def get_contexto_faq() -> str:
    """Construye el texto de FAQ desde preguntas/respuestas para el system prompt."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute(
            "SELECT p.contenido AS pregunta, r.contenido AS respuesta "
            "FROM preguntas p LEFT JOIN respuestas r ON p.id = r.pregunta_id"
        )
        rows = cur.fetchall()
        if not rows:
            return ""
        texto = "Temas frecuentes que puedes usar como referencia:\n"
        for row in rows:
            if row.get("respuesta"):
                texto += f"- P: {row['pregunta']} → R: {row['respuesta']}\n"
        return texto
    finally:
        conn.close()

def get_suggestions() -> list[dict]:
    """Lista de preguntas sugeridas (menú)."""
    conn = get_connection()
    try:
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT id, contenido FROM preguntas")
        return cur.fetchall()
    finally:
        conn.close()
