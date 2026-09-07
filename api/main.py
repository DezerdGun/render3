"""Xarajat API — учёт расходов в сумах.

FastAPI + sqlite3. Фронтенд на Nuxt ходит сюда за данными.
"""

from __future__ import annotations

import os
from contextlib import asynccontextmanager
from datetime import date
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

from db import connect, init_db
from models import CATEGORIES, Expense, ExpenseIn


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="Xarajat API", version="1.0.0", lifespan=lifespan)

origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in origins if o.strip()],
    allow_methods=["*"],
    allow_headers=["*"],
)


def row_to_expense(row) -> dict:
    return {
        "id": row["id"],
        "title": row["title"],
        "amount": row["amount"],
        "category": row["category"],
        "spent_on": row["spent_on"],
        "createdAt": row["createdAt"],
    }


@app.get("/api/health")
def health() -> dict:
    with connect() as conn:
        total = conn.execute("SELECT COUNT(*) AS n FROM expenses").fetchone()["n"]
    return {"status": "ok", "runtime": "fastapi", "expenses": total}


@app.get("/api/categories")
def categories() -> dict:
    return {"categories": CATEGORIES}


@app.get("/api/expenses", response_model=list[Expense])
def list_expenses(limit: int = 100) -> list[dict]:
    limit = max(1, min(limit, 500))
    with connect() as conn:
        rows = conn.execute(
            "SELECT * FROM expenses ORDER BY spent_on DESC, id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [row_to_expense(r) for r in rows]


@app.post("/api/expenses", response_model=Expense, status_code=201)
def create_expense(payload: ExpenseIn) -> dict:
    spent_on = payload.spent_on or date.today()
    with connect() as conn:
        cur = conn.execute(
            "INSERT INTO expenses (title, amount, category, spent_on) VALUES (?, ?, ?, ?)",
            (payload.title, payload.amount, payload.category, spent_on.isoformat()),
        )
        row = conn.execute("SELECT * FROM expenses WHERE id = ?", (cur.lastrowid,)).fetchone()
    return row_to_expense(row)


@app.delete("/api/expenses/{expense_id}", status_code=204, response_class=Response)
def delete_expense(expense_id: int) -> Response:
    with connect() as conn:
        cur = conn.execute("DELETE FROM expenses WHERE id = ?", (expense_id,))
        if cur.rowcount == 0:
            raise HTTPException(status_code=404, detail="Xarajat topilmadi")
    return Response(status_code=204)


@app.get("/api/stats")
def stats() -> dict:
    with connect() as conn:
        rows = conn.execute(
            "SELECT category, SUM(amount) AS total, COUNT(*) AS count "
            "FROM expenses GROUP BY category ORDER BY total DESC"
        ).fetchall()
        overall = conn.execute(
            "SELECT COALESCE(SUM(amount), 0) AS total, COUNT(*) AS count FROM expenses"
        ).fetchone()

    return {
        "total": overall["total"],
        "count": overall["count"],
        "byCategory": [
            {"category": r["category"], "total": r["total"], "count": r["count"]} for r in rows
        ],
    }


# Optional single-service deployment: serve generated Nuxt files after API routes.
# Existing API-only Docker and local workflows do not set STATIC_DIR.
static_dir = os.getenv("STATIC_DIR")
if static_dir:
    app.mount("/", StaticFiles(directory=Path(static_dir), html=True), name="frontend")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        app,
        host=os.getenv("HOST", "0.0.0.0"),
        port=int(os.getenv("PORT", "8000")),
    )
