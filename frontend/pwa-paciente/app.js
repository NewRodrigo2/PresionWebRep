const API_BASE_URL = "http://localhost:8000/api/v1";
const form = document.getElementById("form-lectura");
const loginButton = document.getElementById("ingresar-passkey");
const logoutButton = document.getElementById("cerrar-sesion");
const authStatus = document.getElementById("estado-sesion");
const activationSection = document.getElementById("alta-passkey");
const activationForm = document.getElementById("form-alta-passkey");
const tokenCard = document.getElementById("token-card");
const tokenStatus = document.getElementById("estado-token");
const requestReactivationButton = document.getElementById("solicitar-reactivacion");
const resultadoBox = document.getElementById("resultado");
const resultadoTitulo = document.getElementById("resultado-titulo");
const resultadoDetalle = document.getElementById("resultado-detalle");

function mostrarMensaje(titulo, detalle, variante = "") {
  resultadoBox.classList.remove("oculto", "verde", "amarillo", "rojo");
  if (variante) resultadoBox.classList.add(variante);
  resultadoTitulo.textContent = titulo;
  resultadoDetalle.textContent = detalle;
}

function bytesDesdeBase64Url(value) {
  const base64 = value.replace(/-/g, "+").replace(/_/g, "/");
  const padded = base64 + "=".repeat((4 - (base64.length % 4)) % 4);
  return Uint8Array.from(atob(padded), (character) => character.charCodeAt(0));
}

function base64UrlDesdeBytes(value) {
  if (value == null) return null;
  const bytes = new Uint8Array(value);
  let binary = "";
  bytes.forEach((byte) => (binary += String.fromCharCode(byte)));
  return btoa(binary).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/g, "");
}

function serializarCredencial(credential) {
  const response = {};
  for (const key of [
    "clientDataJSON",
    "authenticatorData",
    "signature",
    "userHandle",
    "attestationObject",
  ]) {
    if (key in credential.response) {
      response[key] = base64UrlDesdeBytes(credential.response[key]);
    }
  }
  return {
    id: credential.id,
    rawId: base64UrlDesdeBytes(credential.rawId),
    type: credential.type,
    response,
  };
}

function prepararOpciones(options) {
  options.challenge = bytesDesdeBase64Url(options.challenge);
  if (options.user?.id) options.user.id = bytesDesdeBase64Url(options.user.id);
  for (const credential of options.allowCredentials || options.excludeCredentials || []) {
    credential.id = bytesDesdeBase64Url(credential.id);
  }
  return options;
}

function actualizarSesion() {
  const signedIn = Boolean(sessionStorage.getItem("presionweb_access_token"));
  authStatus.textContent = signedIn
    ? "Sesión iniciada con passkey."
    : "Inicia sesión con tu passkey para registrar lecturas.";
  form.querySelector("button[type='submit']").disabled = !signedIn;
  logoutButton.classList.toggle("oculto", !signedIn);
  loginButton.classList.toggle("oculto", signedIn);
  tokenCard.classList.toggle("oculto", !signedIn);
  if (signedIn) actualizarEstadoToken();
}

async function actualizarEstadoToken() {
  requestReactivationButton.classList.add("oculto");
  try {
    const data = await apiRequest("/paciente/me/solicitudes-reactivacion-token/actual");
    if (data.solicitud?.estado === "PENDIENTE") {
      tokenStatus.textContent = "Solicitud enviada. El equipo administrativo la revisará.";
    } else if (data.estado_token === "ACTIVO" && data.solicitud?.estado === "RESUELTA") {
      tokenStatus.textContent = "Token nuevo disponible. Es el mismo token que ya tienes.";
    } else if (data.estado_token === "ACTIVO") {
      tokenStatus.textContent = "Tu token está activo.";
    } else if (data.estado_token === "REVOCADO") {
      tokenStatus.textContent = "Tu token está revocado.";
      requestReactivationButton.classList.remove("oculto");
    } else {
      tokenStatus.textContent = "El token está vencido o aún no se ha generado.";
    }
  } catch (error) {
    tokenStatus.textContent = error.message;
  }
}

async function apiRequest(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  const token = sessionStorage.getItem("presionweb_access_token");
  if (token) headers.Authorization = `Bearer ${token}`;
  const response = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  if (response.status === 204) return null;
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    if (response.status === 401 && token) {
      sessionStorage.removeItem("presionweb_access_token");
      actualizarSesion();
    }
    throw new Error(data.error?.message || "No se pudo completar la solicitud.");
  }
  return data;
}

loginButton.addEventListener("click", async () => {
  if (!window.PublicKeyCredential || !navigator.credentials) {
    mostrarMensaje("Este dispositivo no admite passkeys", "Abre la app en un navegador compatible.", "rojo");
    return;
  }
  loginButton.disabled = true;
  try {
    const challenge = await apiRequest("/paciente/auth/passkey/opciones", { method: "POST", body: "{}" });
    const assertion = await navigator.credentials.get({ publicKey: prepararOpciones(challenge.publicKey) });
    const session = await apiRequest("/paciente/auth/passkey/verificar", {
      method: "POST",
      body: JSON.stringify({ challenge_id: challenge.challenge_id, credential: serializarCredencial(assertion) }),
    });
    sessionStorage.setItem("presionweb_access_token", session.access_token);
    actualizarSesion();
    mostrarMensaje("Sesión iniciada", "Ya puedes registrar una lectura.", "verde");
  } catch (error) {
    mostrarMensaje("No se pudo iniciar sesión", error.message, "rojo");
  } finally {
    loginButton.disabled = false;
  }
});

activationForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const code = new URLSearchParams(window.location.hash.slice(1)).get("activacion");
  const submitButton = activationForm.querySelector("button[type='submit']");
  submitButton.disabled = true;
  try {
    const challenge = await apiRequest("/paciente/activaciones-passkey/opciones", {
      method: "POST",
      body: JSON.stringify({ codigo: code }),
    });
    if (challenge.proposito === "RECUPERACION") {
      activationForm.querySelectorAll(".campo").forEach((field) => field.classList.add("oculto"));
    } else {
      document.getElementById("nombre").required = true;
      document.getElementById("apellidos").required = true;
    }
    const registration = await navigator.credentials.create({
      publicKey: prepararOpciones(challenge.publicKey),
    });
    const payload = {
      codigo: code,
      challenge_id: challenge.challenge_id,
      credential: serializarCredencial(registration),
    };
    for (const [key, id] of [
      ["nombre", "nombre"],
      ["apellidos", "apellidos"],
      ["correo", "correo"],
      ["fecha_nacimiento", "fecha-nacimiento"],
      ["sexo", "sexo"],
      ["telefono", "telefono"],
    ]) {
      const value = document.getElementById(id).value.trim();
      if (value) payload[key] = value;
    }
    const session = await apiRequest("/paciente/activaciones-passkey/completar", {
      method: "POST",
      body: JSON.stringify(payload),
    });
    sessionStorage.setItem("presionweb_access_token", session.access_token);
    window.history.replaceState(null, "", window.location.pathname + window.location.search);
    activationSection.classList.add("oculto");
    actualizarSesion();
    mostrarMensaje("Acceso activado", "Ya puedes registrar tu primera lectura.", "verde");
  } catch (error) {
    mostrarMensaje("No se pudo activar el acceso", error.message, "rojo");
  } finally {
    submitButton.disabled = false;
  }
});

logoutButton.addEventListener("click", async () => {
  try {
    await apiRequest("/paciente/auth/passkey/cerrar-sesion", { method: "POST" });
  } catch (_) {
    // Se elimina la sesión local aunque el servidor no esté disponible.
  }
  sessionStorage.removeItem("presionweb_access_token");
  actualizarSesion();
});

requestReactivationButton.addEventListener("click", async () => {
  requestReactivationButton.disabled = true;
  try {
    await apiRequest("/paciente/me/solicitudes-reactivacion-token", {
      method: "POST",
      body: "{}",
    });
    await actualizarEstadoToken();
  } catch (error) {
    tokenStatus.textContent = error.message;
  } finally {
    requestReactivationButton.disabled = false;
  }
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const sistolica = Number(document.getElementById("sistolica").value);
  const diastolica = Number(document.getElementById("diastolica").value);
  const pulso = Number(document.getElementById("pulso").value);
  const comentarios = document.getElementById("notas").value.trim() || null;
  if (sistolica <= diastolica) {
    mostrarMensaje("Revisa los valores", "La presión sistólica debe ser mayor que la diastólica.", "amarillo");
    return;
  }
  try {
    const data = await apiRequest("/lecturas", {
      method: "POST",
      body: JSON.stringify({
        sistolica,
        diastolica,
        pulso,
        comentarios,
        zona_horaria_registro: Intl.DateTimeFormat().resolvedOptions().timeZone,
      }),
    });
    const estado = String(data.estado).toLowerCase();
    const variante = ["verde", "amarillo", "rojo"].includes(estado) ? estado : "";
    mostrarMensaje(
      `Lectura registrada — Estado: ${data.estado}`,
      `Presión: ${data.sistolica}/${data.diastolica} mmHg | Pulso: ${data.pulso} lpm`,
      variante,
    );
    form.reset();
  } catch (error) {
    mostrarMensaje("No se pudo guardar la lectura", error.message, "rojo");
  }
});

actualizarSesion();
const activationCode = new URLSearchParams(window.location.hash.slice(1)).get("activacion");
if (activationCode) {
  activationSection.classList.remove("oculto");
  loginButton.classList.add("oculto");
}
