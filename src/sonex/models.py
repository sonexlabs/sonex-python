from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class Voice(BaseModel):
    id: str
    name: str
    language: str | None = None
    languages: list[str] = []
    gender: str | None = None
    provider: str | None = None
    type: str | None = None
    preview_url: str | None = None
    tags: list[str] = []
    created_at: datetime | None = None


class ClonedVoice(Voice):
    pass


class PaginatedMeta(BaseModel):
    total: int
    page: int
    per_page: int


class Wallet(BaseModel):
    balance: float
    currency: str


class ServiceCredit(BaseModel):
    service: str
    available: float
    next_expiry: datetime | None = None


class Balance(BaseModel):
    wallet: Wallet
    credits: list[ServiceCredit] = []