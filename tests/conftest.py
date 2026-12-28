import os
import tempfile
from pathlib import Path

# Precisa vir antes de importar app: o engine é criado na importação.
_tmp = tempfile.TemporaryDirectory()
TEST_DB = Path(_tmp.name) / "test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"
os.environ.pop("BASE_URL", None)
