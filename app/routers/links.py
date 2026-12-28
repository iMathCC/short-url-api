import os
from datetime import UTC, datetime
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, HttpUrl
from sqlalchemy.orm import Session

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


DbSession = Annotated[Session, Depends(get_db)]


class LinkCreate(BaseModel):
    url: HttpUrl


class LinkCreated(BaseModel):
    short_url: str
    original_url: str
    short_code: str


class LinkDetails(BaseModel):
    short_code: str
    original_url: str
    clicks: int
    created_at: datetime


class ErrorMessage(BaseModel):
    detail: str


NOT_FOUND = {404: {"model": ErrorMessage, "description": "Link não encontrado"}}
NO_CODE = {
    503: {"model": ErrorMessage, "description": "Não foi possível gerar um código"}
}


@router.post("/shorten", status_code=201, response_model=LinkCreated, responses=NO_CODE)
def create_link(payload: LinkCreate, db: DbSession):
    try:
        link = link_service.create_short_link(db, str(payload.url))
    except link_service.NoShortCodeAvailable:
        raise HTTPException(
            status_code=503, detail="Não foi possível gerar um código. Tente novamente."
        ) from None
    base_url = os.getenv("BASE_URL", "http://localhost:8000").rstrip("/")
    return LinkCreated(
        short_url=f"{base_url}/{link.short_code}",
        original_url=link.original_url,
        short_code=link.short_code,
    )


@router.get("/links/{short_code}", response_model=LinkDetails, responses=NOT_FOUND)
def get_link_details(short_code: str, db: DbSession):
    link = link_service.get_link(db, short_code)
    if link is None:
        raise HTTPException(status_code=404, detail="Link não encontrado")
    return LinkDetails(
        short_code=link.short_code,
        original_url=link.original_url,
        clicks=link.clicks,
        # O SQLite não guarda o fuso; o valor é gravado em UTC
        created_at=link.created_at.replace(tzinfo=UTC),
    )


@router.get(
    "/{short_code}",
    status_code=307,
    response_class=RedirectResponse,
    responses=NOT_FOUND,
)
def redirect_link(short_code: str, db: DbSession):
    original_url = link_service.visit_link(db, short_code)
    if original_url is None:
        raise HTTPException(status_code=404, detail="Link não encontrado")
    # Sem cache, para que todo acesso passe pela API e seja contado
    return RedirectResponse(
        url=original_url, status_code=307, headers={"Cache-Control": "no-store"}
    )
