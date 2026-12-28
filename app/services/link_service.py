import string
import random

from sqlalchemy import update
from sqlalchemy.orm import Session
from app.models.link import Link

def generate_short_code(length=6):
    characters = string.ascii_letters + string.digits
    return "".join(random.choice(characters) for _ in range(length))

def create_short_link(db: Session, original_url: str):
    # Gera código e verifica se já existe
    short_code = generate_short_code()
    while db.query(Link).filter(Link.short_code == short_code).first():
        short_code = generate_short_code()
    
    new_link = Link(original_url=original_url, short_code=short_code)
    db.add(new_link)
    db.commit()
    db.refresh(new_link)
    return new_link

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
