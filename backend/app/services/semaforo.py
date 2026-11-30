from app.models.lectura import EstadoSemaforo
from app.models.paciente import Paciente


def evaluar_semaforo(
    paciente: Paciente,
    sistolica: int,
    diastolica: int,
    pulso: int,
) -> EstadoSemaforo:
    """
    Evalúa el estado del semáforo a partir de los umbrales definidos para el paciente.
    Si el paciente no tiene umbrales de presión configurados, devuelve SIN_CLASIFICAR.
    """
    if paciente.sistolica_alta is None or paciente.diastolica_alta is None:
        return EstadoSemaforo.SIN_CLASIFICAR

    pulso_minimo = paciente.pulso_bajo if paciente.pulso_bajo is not None else 50

    # Alerta alta (ROJO): supera umbrales altos o pulso muy bajo
    if (
        sistolica >= paciente.sistolica_alta + 15
        or diastolica >= paciente.diastolica_alta + 10
        or pulso < pulso_minimo
    ):
        return EstadoSemaforo.ROJO

    # Precaución (AMARILLO): alcanza o se acerca al umbral configurado
    if sistolica >= paciente.sistolica_alta or diastolica >= paciente.diastolica_alta:
        return EstadoSemaforo.AMARILLO

    return EstadoSemaforo.VERDE