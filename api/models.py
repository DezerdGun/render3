from __future__ import annotations

from datetime import date

from pydantic import BaseModel, Field, field_validator

CATEGORIES = ["oziq-ovqat", "transport", "uy", "aloqa", "koʻngilochar", "boshqa"]


class ExpenseIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    amount: int = Field(gt=0, le=10_000_000_000, description="Сумма в сумах, целое число")
    category: str = "boshqa"
    spent_on: date | None = None

    @field_validator("title")
    @classmethod
    def strip_title(cls, v: str) -> str:
        cleaned = v.strip()
        if not cleaned:
            raise ValueError("Nomi bo‘sh bo‘lishi mumkin emas")
        return cleaned

    @field_validator("category")
    @classmethod
    def known_category(cls, v: str) -> str:
        return v if v in CATEGORIES else "boshqa"


class Expense(ExpenseIn):
    id: int
    spent_on: date
    createdAt: str
