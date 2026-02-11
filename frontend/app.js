// URL base de la API Flask
const API_URL = "http://localhost:5000/api";

// Este ID identifica la sesión del estudiante
let sessionId = null;

// ================= LOGIN =================
function login() {

  // Obtener el valor escrito en el input de cédula
  const cedula = document.getElementById("cedula").value;

//Mostrar mensaje de "escribiendo..." mientras se espera la respuesta del backend
addMessage("Asistente", "✍️ Escribiendo...", "msg-bot");

  // Llamada POST al endpoint /api/auth
  fetch(`${API_URL}/auth`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    // Se envía la cédula en formato JSON
    body: JSON.stringify({ cedula })
  })
  // Convertimos la respuesta HTTP a JSON
  .then(res => res.json())
  .then(data => {

    // Si la API responde con error
    if (!data.ok) {
      document.getElementById("login-error").innerText = data.error;
      return;
    }

    // Guardamos el session_id que devuelve el backend
    sessionId = data.session_id;
    // Ocultamos el login
    document.getElementById("login").classList.add("hidden");
    // Mostramos el chat
    document.getElementById("chat").classList.remove("hidden");
    // Mensaje de bienvenida con datos del usuario
    document.getElementById("welcome").innerText =
      `👋 Hola, ${data.usuario.nombre_completo} (${data.usuario.programa})`;
    // Cargar sugerencias desde la base de datos
    loadSuggestions();
  });
}

// ================= CHAT =================
function sendMessage() {

  // Input del mensaje
  const input = document.getElementById("messageInput");
  // Texto escrito por el usuario
  const message = input.value;
  // No enviar mensajes vacíos
  if (!message) return;
  // Mostrar inmediatamente el mensaje del usuario
  addMessage("Tú", message, "msg-user");
  // Limpiar el input
  input.value = "";
  // Enviar mensaje al backend
  fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      // Identificador de la sesión
      session_id: sessionId,
      // Mensaje del usuario
      message: message
    })
  })
  .then(res => res.json())
  .then(data => {

    // Si todo sale bien, mostrar la respuesta del bot
    if (data.ok) {
      addMessage("Asistente", data.reply, "msg-bot");
    }
  });
}

// ================= MOSTRAR MENSAJES =================
function addMessage(author, text, cssClass) {

  // Crear un nuevo elemento div
  const div = document.createElement("div");
  // Asignar clase CSS (usuario o bot)
  div.className = cssClass;
  // Texto que se va a mostrar
  div.innerText = `${author}: ${text}`;
  // Agregar el mensaje al contenedor de mensajes
  document.getElementById("messages").appendChild(div);
  // Auto-scroll hacia abajo
  div.scrollIntoView();
}

// ================= SUGERENCIAS =================
function loadSuggestions() {
  // Llamada GET al endpoint /api/suggestions
  fetch(`${API_URL}/suggestions`)
    .then(res => res.json())
    .then(data => {
      // Lista HTML donde se insertan las sugerencias
      const ul = document.getElementById("suggestions");
      // Recorrer cada sugerencia
      data.suggestions.forEach(s => {
        // Crear elemento <li>
        const li = document.createElement("li");
        // Texto visible de la sugerencia
        li.innerText = s.contenido;
        // Al hacer clic, copiar la sugerencia al input
        li.onclick = () => {
          document.getElementById("messageInput").value = s.contenido;
        };
        // Agregar a la lista
        ul.appendChild(li);
      });
    });
}
