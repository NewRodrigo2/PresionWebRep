from datetime import datetime, timezone

from app.models.seguimiento import Asignacion
from app.models.usuario import RolUsuario
from app.schemas.administracion import CrearPacienteRequest
from tests.helpers import make_patient, make_physician, make_user


def test_paciente_puede_omitir_correo() -> None:
    payload = CrearPacienteRequest(nombre="Ana", apellidos="Prueba")
    assert payload.correo is None


def test_captura_asigna_hora_servidor_y_lectura_es_inmutable(client, db, act_as):
    patient_user, patient = make_patient(db)
    act_as(patient_user)
    before = datetime.now(timezone.utc)

    response = client.post(
        "/api/v1/lecturas",
        json={
            "sistolica": 120,
            "diastolica": 80,
            "pulso": 60,
            "zona_horaria_registro": "America/Matamoros",
            "fecha_hora": "2000-01-01T00:00:00Z",
        },
    )
    assert response.status_code == 201
    reading = response.json()
    assert reading["paciente_id"] == patient.id
    recorded_at = datetime.fromisoformat(reading["fecha_hora"].replace("Z", "+00:00"))
    assert recorded_at.replace(tzinfo=None) > before.replace(tzinfo=None)

    for method in ("PATCH", "PUT", "DELETE"):
        result = client.request(
            method,
            f"/api/v1/lecturas/me/{reading['id']}",
            json={"sistolica": 200},
        )
        assert result.status_code == 405

    unchanged = client.get(f"/api/v1/lecturas/me/{reading['id']}")
    assert unchanged.status_code == 200
    assert unchanged.json()["sistolica"] == 120


def test_permisos_separan_lecturas_de_paciente_y_medico(client, db, act_as):
    patient_user, patient = make_patient(db)
    physician_user, _ = make_physician(db, email="medico@example.test")

    act_as(physician_user)
    assert client.get("/api/v1/lecturas/me").status_code == 403
    assert client.get(f"/api/v1/medico/pacientes/{patient.id}/lecturas").status_code == 200

    act_as(patient_user)
    assert client.get(f"/api/v1/medico/pacientes/{patient.id}/lecturas").status_code == 403

    admin = make_user(db, RolUsuario.ADMIN, email="admin@example.test")
    act_as(admin)
    assert client.get(f"/api/v1/medico/pacientes/{patient.id}/lecturas").status_code == 403


def test_solo_medico_principal_puede_cambiar_umbrales(client, db, act_as):
    _, patient = make_patient(db)
    principal_user, principal = make_physician(db, email="principal@example.test")
    other_user, _ = make_physician(db, email="otro@example.test")
    db.add(
        Asignacion(
            medico_id=principal.id,
            paciente_id=patient.id,
            es_medico_principal=True,
            activa=True,
        )
    )
    db.commit()
    payload = {
        "sistolica_amarilla": 130,
        "sistolica_roja": 140,
        "diastolica_amarilla": 85,
        "diastolica_roja": 90,
        "sistolica_aislada_roja_desde": 141,
        "pulso_rojo_menor_que": 50,
    }

    act_as(other_user)
    denied = client.put(f"/api/v1/medico/pacientes/{patient.id}/umbrales", json=payload)
    assert denied.status_code == 403

    act_as(principal_user)
    allowed = client.put(f"/api/v1/medico/pacientes/{patient.id}/umbrales", json=payload)
    assert allowed.status_code == 200
    assert allowed.json()["configurada"] is True
