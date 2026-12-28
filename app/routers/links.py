from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel, HttpUrl
from app.database import SessionLocal
from app.services import link_service

router = APIRouter()

# Dependência do Banco
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

class LinkCreate(BaseModel):
    url: HttpUrl

@router.post("/shorten")
def create_link(payload: LinkCreate, db: Session = Depends(get_db)):
    try:
        link = link_service.create_short_link(db, str(payload.url))
    except link_service.NoShortCodeAvailable:
        raise HTTPException(
            status_code=503, detail="Não foi possível gerar um código. Tente novamente."
        ) from None
    return {
        "short_url": f"http://localhost:8000/{link.short_code}",
        "original_url": link.original_url,
        "short_code": link.short_code
    }

@router.get("/{short_code}")
def redirect_link(short_code: str, db: Session = Depends(get_db)):
    original_url = link_service.visit_link(db, short_code)
    if original_url is None:
        raise HTTPException(status_code=404, detail="Link não encontrado")
    # 307 preserva o método, ideal para redirecionamento simples
    return RedirectResponse(url=original_url, status_code=307)
