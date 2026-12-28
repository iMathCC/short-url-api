import os
import tempfile
from pathlib import Path

import pytest

# Precisa vir antes de importar app: o engine é criado na importação.
_tmp = tempfile.TemporaryDirectory()
TEST_DB = Path(_tmp.name) / "test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"
os.environ.pop("BASE_URL", None)

from app.database import Base, engine  # noqa: E402
from app.models import link  # noqa: E402, F401 (registra a tabela)


@pytest.fixture(autouse=True)
def empty_database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
