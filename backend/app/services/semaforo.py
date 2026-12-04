from app.models.lectura import EstadoSemaforo
from app.models.seguimiento import ConfiguracionAlertas


def evaluar_semaforo(
    *,
    configuracion: ConfiguracionAlertas | None,
    sistolica: int,
    diastolica: int,
    pulso: int,
) -> EstadoSemaforo:
    """Calcula el estado una sola vez al registrar; después se conserva inmutable."""
    if configuracion is None:
        return EstadoSemaforo.SIN_CLASIFICAR

    pulso_rojo = pulso < configuracion.pulso_rojo_menor_que
    if diastolica < 90:
        # Decisión 033: en sistólica aislada, exactamente 140 es AMARILLO
        # y todo valor superior es ROJO (corte configurable inicial 141).
        presion_roja = sistolica >= configuracion.sistolica_aislada_roja_desde
    else:
        presion_roja = (
            sistolica >= configuracion.sistolica_roja
            or diastolica >= configuracion.diastolica_roja
        )

    if presion_roja or pulso_rojo:
        return EstadoSemaforo.ROJO

    presion_amarilla = (
        sistolica >= configuracion.sistolica_amarilla
        or diastolica >= configuracion.diastolica_amarilla
    )
    if presion_amarilla:
        return EstadoSemaforo.AMARILLO
    return EstadoSemaforo.VERDE
