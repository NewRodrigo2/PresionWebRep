from pathlib import Path

from alembic.config import Config
from alembic.script import ScriptDirectory


def test_migraciones_forman_una_cadena_lineal():
    backend_root = Path(__file__).resolve().parents[1]
    config = Config(str(backend_root / "alembic.ini"))
    scripts = ScriptDirectory.from_config(config)
    revisions = {script.revision: script.down_revision for script in scripts.walk_revisions()}

    assert revisions["0001_esquema_inicial"] is None
    assert revisions["0002_rate_limit_buckets"] == "0001_esquema_inicial"
    assert scripts.get_current_head() == "0002_rate_limit_buckets"
