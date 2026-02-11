import mysql.connector
import ollama 

# Conexión a MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="pass",   # tu contraseña
    database="chatbotsql"  # tu base workbench
)

cursor = db.cursor(dictionary=True)  # dictionary=True para obtener resultados como diccionario

print("Hola! Soy tu asistente de virtual. ¿Como te puedo ayudar?")

# Datos del estudiante 
cedula_estudiante = input("Digite su numero de documento sin espacios ni puntos: ").strip()

# Validar si el estudiante existe por cédula
cursor.execute("SELECT * FROM usuarios WHERE cedula = %s", (cedula_estudiante,))
usuario = cursor.fetchone()

if usuario:
    print("\n✅ Estudiante encontrado en la base de datos:")
    print(f"Cédula: {usuario['cedula']}")
    print(f"Nombre completo: {usuario['nombre_completo']}")
    print(f"Celular: {usuario['celular']}")
    print(f"Correo electrónico: {usuario['correo_electronico']}")
    print(f"Programa: {usuario['programa']}\n")
else:
    print("❌ Estudiante no registrado. Por favor validar de nuevo o contactese con la administración.")
    db.close()
    exit()

#modelo Ollama
model = "llama3.2"
history = []

#Menu preguntas
cursor.execute("SELECT p.contenido AS pregunta, r.contenido AS respuesta FROM preguntas p LEFT JOIN respuestas r ON p.id = r.pregunta_id")
faq_db = cursor.fetchall()
contexto_faq = ""
if faq_db:
    contexto_faq = "Temas frecuentes que puedes usar como referencia:\n"
    for row in faq_db:
        if row.get("respuesta"):
            contexto_faq += f"- P: {row['pregunta']} → R: {row['respuesta']}\n"

system_prompt = (
    f"Eres un asistente virtual universitario. Ayudas al estudiante {usuario['nombre_completo']} del programa {usuario['programa']}. "
    "Responde de forma clara, amable y concisa. Si la pregunta está relacionada con temas institucionales, usa esta información cuando sea útil:\n\n"
    f"{contexto_faq}\n\n"
    "Responde siempre en el mismo idioma en que te escriba el estudiante."
)

# Mensaje del sistema para dar contexto al modelo
history.append({"role": "system", "content": system_prompt})

print("\n" + "="*50)
print("💬 Chat dinámico activado. Escribe lo que quieras preguntar:")
print("  'menu' = ver sugerencias | Comandos: 'exit' o 'quit' = salir ")
print("="*50)

# Chat dinámico (estilo ChatGPT)
while True:
    try:
        user_input = input("\nTú: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\nHasta luego, éxito en tus estudios!")
        break

    if not user_input:
        continue

    if user_input.lower() in {"exit", "quit"}:
        print("Hasta luego, éxito en tus estudios!")
        break

    if user_input.lower() == "menu":
        print("\n📋 Sugerencias (puedes copiar o escribir algo similar):")
        cursor.execute("SELECT * FROM preguntas")
        preguntas = cursor.fetchall()
        for p in preguntas:
            print(f"  • {p['contenido']}")
        continue


    # Enviar mensaje a Ollama
    history.append({"role": "user", "content": user_input})

    try:
        print("\nAsistente: ", end="", flush=True)
        bot_message_content = ""
        response = ollama.chat(model=model, messages=history, stream=True)
        for chunk in response:
            if chunk.message.content:
                bot_message_content += chunk.message.content
                print(chunk.message.content, end="", flush=True)
        print()
        history.append({"role": "assistant", "content": bot_message_content})
    except Exception as e:
        print(f"\n⚠️ Error al conectar con Ollama: {e}")
        history.pop()  # quitar el mensaje del usuario si falló

