import os
import json
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
import mysql.connector
from dotenv import load_dotenv
from agent import run_agent

load_dotenv()

app = FastAPI(title="Pharma CRM API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def get_db():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", 3306)),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD", "Xworkzodc@123"),
        database=os.getenv("DB_NAME", "pharma_crm"),
    )

# ── Pydantic models ──────────────────────────────────────────────
class InteractionCreate(BaseModel):
    hcp_name: str
    hcp_type: str = "doctor"
    date: str
    mode: str = "visit"
    notes: str
    follow_up: Optional[str] = None

class ChatMessage(BaseModel):
    message: str
    history: List[dict] = []

# ── REST endpoints ───────────────────────────────────────────────
@app.get("/interactions")
def get_interactions():
    try:
        db = get_db()
        cur = db.cursor(dictionary=True)
        cur.execute("SELECT * FROM interactions ORDER BY created_at DESC")
        rows = cur.fetchall()
        db.close()
        return [dict(r) for r in rows]
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/interactions")
def create_interaction(data: InteractionCreate):
    try:
        from langchain_groq import ChatGroq
        llm = ChatGroq(
            model="llama-3.1-8b-instant",
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0,
        )
        summary = llm.invoke(
            f"Summarize this pharma rep meeting note in one sentence: {data.notes}"
        ).content

        db = get_db()
        cur = db.cursor()
        cur.execute(
            """INSERT INTO interactions
               (hcp_name, hcp_type, date, mode, notes, summary, follow_up)
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (data.hcp_name, data.hcp_type, data.date,
             data.mode, data.notes, summary, data.follow_up),
        )
        db.commit()
        new_id = cur.lastrowid
        db.close()
        return {"id": new_id, "summary": summary, "message": "Interaction logged successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.put("/interactions/{interaction_id}")
def update_interaction(interaction_id: int, data: dict):
    try:
        db = get_db()
        cur = db.cursor()
        allowed = {"hcp_name","hcp_type","date","mode","notes","follow_up"}
        updates = {k: v for k, v in data.items() if k in allowed}
        if not updates:
            raise HTTPException(status_code=400, detail="No valid fields to update")
        set_clause = ", ".join([f"{k} = %s" for k in updates])
        cur.execute(
            f"UPDATE interactions SET {set_clause} WHERE id = %s",
            (*updates.values(), interaction_id),
        )
        db.commit()
        db.close()
        return {"message": f"Interaction {interaction_id} updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/interactions/{interaction_id}")
def delete_interaction(interaction_id: int):
    try:
        db = get_db()
        cur = db.cursor()
        cur.execute("DELETE FROM interactions WHERE id = %s", (interaction_id,))
        db.commit()
        db.close()
        return {"message": f"Interaction {interaction_id} deleted"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/agent/chat")
async def chat(data: ChatMessage):
    try:
        reply = await run_agent(data.message, data.history)
        return {"reply": reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
def root():
    return {"status": "Pharma CRM API is running"}