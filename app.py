import os
from contextlib import closing
from pathlib import Path
import sqlite3
from typing import Literal

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, ConfigDict, Field

app = FastAPI(title="LabPulse")
ROOT = Path(__file__).parent
DB = os.getenv("LABPULSE_DB", ROOT / "lab.sqlite3")


class Report(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    asset: str = Field(pattern=r"^[A-Z0-9-]{2,24}$")
    problem: str = Field(min_length=5, max_length=160)
    priority: Literal["Alta", "Media", "Baja"]


class Resolution(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")
    solution: str = Field(min_length=5, max_length=200)


def connect():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    db.execute("""CREATE TABLE IF NOT EXISTS tickets (
        id INTEGER PRIMARY KEY, asset TEXT NOT NULL, problem TEXT NOT NULL,
        priority TEXT NOT NULL, created TEXT DEFAULT CURRENT_TIMESTAMP,
        solution TEXT, resolved TEXT)""")
    return db


@app.get("/")
def home():
    return FileResponse(ROOT / "index.html")


@app.get("/api/tickets")
def tickets():
    with closing(connect()) as db:
        rows = db.execute("""SELECT *, COUNT(*) OVER (PARTITION BY asset) AS reports
            FROM tickets ORDER BY resolved IS NOT NULL,
            CASE priority WHEN 'Alta' THEN 1 WHEN 'Media' THEN 2 ELSE 3 END, id DESC""")
        return [dict(row) for row in rows]


@app.post("/api/tickets", status_code=201)
def create(report: Report):
    with closing(connect()) as db, db:
        cursor = db.execute("INSERT INTO tickets(asset,problem,priority) VALUES(?,?,?)",
                            (report.asset, report.problem, report.priority))
        return {"id": cursor.lastrowid}


@app.patch("/api/tickets/{ticket_id}/resolve")
def resolve(ticket_id: int, detail: Resolution):
    with closing(connect()) as db, db:
        change = db.execute("""UPDATE tickets SET resolved=CURRENT_TIMESTAMP, solution=?
            WHERE id=? AND resolved IS NULL""", (detail.solution, ticket_id))
        if not change.rowcount:
            if db.execute("SELECT 1 FROM tickets WHERE id=?", (ticket_id,)).fetchone():
                raise HTTPException(409, "La incidencia ya fue resuelta")
            raise HTTPException(404, "Incidencia inexistente")
        return {"id": ticket_id, "resolved": True}
