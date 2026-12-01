// Ajusta esta URL base y el ID de prueba cuando pruebes contra tu backend local
const API_BASE_URL = "http://127.0.0.1:8000/api/v1";
const PACIENTE_PRUEBA_ID = "00000000-0000-0000-0000-000000000001";

const form = document.getElementById("form-lectura");
const resultadoBox = document.getElementById("resultado");
const resultadoTitulo = document.getElementById("resultado-titulo");
const resultadoDetalle = document.getElementById("resultado-detalle");

function mostrarMensaje(titulo, detalle, variante = "") {
  resultadoBox.classList.remove("oculto", "verde", "amarillo", "rojo");
  if (variante) {
    resultadoBox.classList.add(variante);
  }
  resultadoTitulo.textContent = titulo;
  resultadoDetalle.textContent = detalle;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const sistolica = Number(document.getElementById("sistolica").value);
  const diastolica = Number(document.getElementById("diastolica").value);
  const pulso = Number(document.getElementById("pulso").value);
  const notasRaw = document.getElementById("notas").value.trim();
  const notas = notasRaw.length > 0 ? notasRaw : null;

  if (sistolica <= diastolica) {
    mostrarMensaje(
      "Revisa los valores",
      "La presión sistólica (alta) debe ser mayor que la presión diastólica (baja).",
      "amarillo"
    );
    return;
  }

  const payload = {
    sistolica,
    diastolica,
    pulso,
    notas,
  };

  try {
    const respuesta = await fetch(
      `${API_BASE_URL}/lecturas/pacientes/${PACIENTE_PRUEBA_ID}`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify(payload),
      }
    );

    const datos = await respuesta.json();

    if (!respuesta.ok) {
      mostrarMensaje(
        "No se pudo guardar la lectura",
        datos.detail || "Verifica los datos e inténtalo de nuevo.",
        "rojo"
      );
      return;
    }

    const estado = String(datos.estado_semaforo || "SIN_CLASIFICAR").toLowerCase();
    const variante = ["verde", "amarillo", "rojo"].includes(estado) ? estado : "";

    mostrarMensaje(
      `Lectura registrada — Semáforo: ${datos.estado_semaforo}`,
      `Presión: ${datos.sistolica}/${datos.diastolica} mmHg | Pulso: ${datos.pulso} lpm`,
      variante
    );
    form.reset();
  } catch (error) {
    // Útil mientras aún no arrancas el servidor o la base de datos en local
    mostrarMensaje(
      "Datos validados en pantalla (sin conexión al servidor aún)",
      `Capturaste ${sistolica}/${diastolica} mmHg y pulso ${pulso} lpm. Cuando levantes el backend en ${API_BASE_URL}, se guardará automáticamente.`,
      "amarillo"
    );
  }
});