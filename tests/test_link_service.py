import random
from concurrent.futures import ThreadPoolExecutor

from fastapi.testclient import TestClient
from sqlalchemy import event
from sqlalchemy.orm import Session

from app.database import SessionLocal, engine
from app.main import app
from app.models.link import Link
from app.services import link_service


def create_link() -> str:
    with SessionLocal() as db:
        return link_service.create_short_link(db, "https://example.com/").short_code


def test_simultaneous_clicks_are_all_counted():
    threads, clicks_per_thread = 8, 25
    short_code = create_link()

    def click_many_times(_):
        for _ in range(clicks_per_thread):
            with SessionLocal() as db:
                link_service.visit_link(db, short_code)

    with ThreadPoolExecutor(threads) as pool:
        list(pool.map(click_many_times, range(threads)))

    with SessionLocal() as db:
        link = db.query(Link).filter_by(short_code=short_code).one()
        assert link.clicks == threads * clicks_per_thread


def test_short_code_does_not_depend_on_random_seed():
    random.seed(1)
    first = link_service.generate_short_code()
    random.seed(1)
    assert link_service.generate_short_code() != first


def test_collision_with_simultaneous_request_generates_another_code(monkeypatch):
    codes = iter(["repete", "livre1"])
    monkeypatch.setattr(link_service, "generate_short_code", lambda: next(codes))

    # Outra requisição grava o mesmo código logo antes do nosso INSERT.
    def rival_inserts_first(*_):
        with Session(engine) as rival:
            rival.add(Link(original_url="https://rival.example/", short_code="repete"))
            rival.commit()

    with SessionLocal() as db:
        event.listen(db, "before_flush", rival_inserts_first, once=True)
        link = link_service.create_short_link(db, "https://example.com/")
        assert link.short_code == "livre1"


def test_returns_503_when_attempts_run_out(monkeypatch):
    used_code = create_link()
    calls = 0

    def always_used():
        nonlocal calls
        calls += 1
        assert calls <= 100, "continuou tentando sem limite"
        return used_code

    monkeypatch.setattr(link_service, "generate_short_code", always_used)
    response = TestClient(app).post("/shorten", json={"url": "https://example.com"})
    assert response.status_code == 503
