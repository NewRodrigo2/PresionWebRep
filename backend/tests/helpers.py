from app.models.paciente import Paciente
from app.models.seguimiento import ConfiguracionAlertas, Medico
from app.models.usuario import RolUsuario, Usuario


def make_user(db, role: RolUsuario, *, email: str | None = None) -> Usuario:
    user = Usuario(
        rol=role,
        nombre="Ana",
        apellidos="Prueba",
        correo=email,
        password_hash=None if role == RolUsuario.PACIENTE else "hash-de-prueba",
        activo=True,
    )
    db.add(user)
    db.flush()
    return user


def make_patient(db, *, email: str | None = None) -> tuple[Usuario, Paciente]:
    user = make_user(db, RolUsuario.PACIENTE, email=email)
    patient = Paciente(usuario_id=user.id)
    db.add(patient)
    db.flush()
    db.add(ConfiguracionAlertas(paciente_id=patient.id))
    db.flush()
    return user, patient


def make_physician(db, *, email: str) -> tuple[Usuario, Medico]:
    user = make_user(db, RolUsuario.MEDICO, email=email)
    physician = Medico(usuario_id=user.id)
    db.add(physician)
    db.flush()
    return user, physician
