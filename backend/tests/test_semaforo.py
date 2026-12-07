import pytest

from app.models.lectura import EstadoSemaforo
from app.models.seguimiento import ConfiguracionAlertas
from app.services.semaforo import evaluar_semaforo


@pytest.fixture
def umbrales() -> ConfiguracionAlertas:
    return ConfiguracionAlertas(
        sistolica_amarilla=130,
        sistolica_roja=140,
        diastolica_amarilla=85,
        diastolica_roja=90,
        sistolica_aislada_roja_desde=141,
        pulso_rojo_menor_que=50,
    )


@pytest.mark.parametrize(
    ("sistolica", "diastolica", "pulso", "esperado"),
    [
        (120, 80, 60, EstadoSemaforo.VERDE),
        (130, 80, 60, EstadoSemaforo.AMARILLO),
        (120, 85, 60, EstadoSemaforo.AMARILLO),
        (140, 89, 60, EstadoSemaforo.AMARILLO),
        (141, 89, 60, EstadoSemaforo.ROJO),
        (139, 90, 60, EstadoSemaforo.ROJO),
        (120, 80, 49, EstadoSemaforo.ROJO),
        (140, 90, 50, EstadoSemaforo.ROJO),
    ],
)
def test_clasificacion_respeta_cortes_aprobados(
    umbrales: ConfiguracionAlertas,
    sistolica: int,
    diastolica: int,
    pulso: int,
    esperado: EstadoSemaforo,
) -> None:
    assert evaluar_semaforo(
        configuracion=umbrales,
        sistolica=sistolica,
        diastolica=diastolica,
        pulso=pulso,
    ) == esperado


def test_sin_configuracion_devuelve_sin_clasificar() -> None:
    assert evaluar_semaforo(
        configuracion=None, sistolica=120, diastolica=80, pulso=60
    ) == EstadoSemaforo.SIN_CLASIFICAR
