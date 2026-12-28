from concurrent.futures import ThreadPoolExecutor

from app.database import SessionLocal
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
