from typing import List, Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from app.db import get_connection
from app.schemas import LeadCreate, LeadNoteOut, LeadOut, LeadStatusUpdate, NoteCreate

app = FastAPI(title="Mini CRM Leads API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 AS ok")
            cur.fetchone()
    return {"status": "ok"}


@app.get("/api/leads", response_model=List[LeadOut])
def list_leads(
    status: Optional[str] = Query(default=None),
    q: Optional[str] = Query(default=None),
):
    query = """
        SELECT id, full_name, email, phone, source, status, created_at, updated_at
        FROM leads
        WHERE 1=1
    """
    params = []

    if status and status != "todos":
        query += " AND status = %s"
        params.append(status)

    if q:
        query += " AND (LOWER(full_name) LIKE %s OR LOWER(COALESCE(email, '')) LIKE %s OR COALESCE(phone, '') LIKE %s)"
        like_q = f"%{q.strip().lower()}%"
        params.extend([like_q, like_q, f"%{q.strip()}%"])

    query += " ORDER BY updated_at DESC, id DESC"

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return cur.fetchall()


@app.post("/api/leads", response_model=LeadOut, status_code=201)
def create_lead(payload: LeadCreate):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO leads (full_name, email, phone, source, status)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING id, full_name, email, phone, source, status, created_at, updated_at
                """,
                (
                    payload.full_name.strip(),
                    payload.email.strip() if payload.email else None,
                    payload.phone.strip() if payload.phone else None,
                    payload.source.strip() or "manual",
                    payload.status,
                ),
            )
            return cur.fetchone()


@app.post("/api/webhooks/leads", response_model=LeadOut, status_code=201)
def webhook_create_lead(payload: LeadCreate):
    data = payload.model_copy(update={"source": payload.source or "webhook"})
    return create_lead(data)


@app.patch("/api/leads/{lead_id}/status", response_model=LeadOut)
def update_lead_status(lead_id: int, payload: LeadStatusUpdate):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE leads
                SET status = %s, updated_at = CURRENT_TIMESTAMP
                WHERE id = %s
                RETURNING id, full_name, email, phone, source, status, created_at, updated_at
                """,
                (payload.status, lead_id),
            )
            updated = cur.fetchone()
            if not updated:
                raise HTTPException(status_code=404, detail="Lead no encontrado")
            return updated


@app.post("/api/leads/{lead_id}/notes", response_model=LeadNoteOut, status_code=201)
def add_lead_note(lead_id: int, payload: NoteCreate):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM leads WHERE id = %s", (lead_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="Lead no encontrado")

            cur.execute(
                """
                INSERT INTO lead_notes (lead_id, note)
                VALUES (%s, %s)
                RETURNING id, lead_id, note, created_at
                """,
                (lead_id, payload.note.strip()),
            )
            note_row = cur.fetchone()

            cur.execute(
                "UPDATE leads SET updated_at = CURRENT_TIMESTAMP WHERE id = %s",
                (lead_id,),
            )
            return note_row


@app.get("/api/leads/{lead_id}/notes", response_model=List[LeadNoteOut])
def list_lead_notes(lead_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT id FROM leads WHERE id = %s", (lead_id,))
            if not cur.fetchone():
                raise HTTPException(status_code=404, detail="Lead no encontrado")

            cur.execute(
                """
                SELECT id, lead_id, note, created_at
                FROM lead_notes
                WHERE lead_id = %s
                ORDER BY created_at DESC, id DESC
                """,
                (lead_id,),
            )
            return cur.fetchall()