import secrets
import string

from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.link import Link

CODE_CHARACTERS = string.ascii_letters + string.digits
CODE_LENGTH = 6
MAX_ATTEMPTS = 5


class NoShortCodeAvailable(Exception):
    """Todas as tentativas geraram códigos que já existem."""


def generate_short_code() -> str:
    return "".join(secrets.choice(CODE_CHARACTERS) for _ in range(CODE_LENGTH))


def create_short_link(db: Session, original_url: str) -> Link:
    # Quem garante o código único é o banco: consultar antes de inserir deixaria
    # duas requisições simultâneas escolherem o mesmo.
    for _ in range(MAX_ATTEMPTS):
        link = Link(original_url=original_url, short_code=generate_short_code())
        db.add(link)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
        else:
            return link
    raise NoShortCodeAvailable


def get_link(db: Session, short_code: str) -> Link | None:
    return db.scalar(select(Link).where(Link.short_code == short_code))


def visit_link(db: Session, short_code: str) -> str | None:
    """Conta um clique e devolve a URL original, ou None se o código não existe."""
    # O banco soma no próprio UPDATE; somar em Python perde cliques simultâneos.
    original_url = db.scalar(
        update(Link)
        .where(Link.short_code == short_code)
        .values(clicks=Link.clicks + 1)
        .returning(Link.original_url)
    )
    db.commit()
    return original_url
