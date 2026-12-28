from app.database import engine
from tests.conftest import TEST_DB


def test_uses_database_url_from_environment():
    assert engine.url.database == str(TEST_DB)
