import json, os
import requests
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image
from pydantic import BaseModel
from sqlalchemy import JSON, Column, Integer, MetaData, Table, create_engine, insert, select, update, String
from invoice import read, check

load_dotenv()
engine = create_engine(os.getenv("DATABASE_URL") or "sqlite:///local.db")
meta = MetaData()
invoices = Table("invoices", meta, Column("id", Integer, primary_key=True),
                 Column("fields", JSON), Column("flags", JSON), Column("status", String(20)))
meta.create_all(engine)
orders = json.load(open("data/orders.json"))

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=[os.getenv("FRONTEND_URL", "http://localhost:5173")],
                   allow_methods=["*"], allow_headers=["*"])

@app.post("/upload")
def upload(file: UploadFile):
    try:
        fields = read(Image.open(file.file))
    except OSError:
        raise HTTPException(400, "Upload a PNG or JPG image")
    flags = check(fields, orders)
    status = "review" if flags else "matched"
    with engine.begin() as db:
        new_id = db.execute(insert(invoices).values(fields=fields, flags=flags, status=status)).inserted_primary_key[0]
    return {"id": new_id, "fields": fields, "flags": flags, "status": status,
            "order": orders.get(fields["po_number"])}

@app.post("/invoices/{invoice_id}/alert")
def alert(invoice_id: int):
    """Sends to Slack only after the clerk confirms."""
    with engine.begin() as db:
        row = db.execute(select(invoices).where(invoices.c.id == invoice_id)).first()
        if not row or not row.flags:
            raise HTTPException(404, "No flagged invoice with that id")
        hook = os.getenv("SLACK_WEBHOOK_URL")
        if not hook:
            raise HTTPException(503, "Add SLACK_WEBHOOK_URL to .env")
        msg = f"{row.fields['invoice_number']}: " + "; ".join(row.flags)
        requests.post(hook, json={"text": msg}, timeout=10).raise_for_status()
        db.execute(update(invoices).where(invoices.c.id == invoice_id).values(status="sent"))
    return {"status": "sent"}

class Question(BaseModel):
    question: str

@app.post("/chat")
def chat(q: Question):
    if not os.getenv("ANTHROPIC_API_KEY"):
        raise HTTPException(503, "Add ANTHROPIC_API_KEY to .env")
    from anthropic import Anthropic
    with engine.connect() as db:
        rows = db.execute(select(invoices).order_by(invoices.c.id.desc()).limit(50)).mappings().all()
    reply = Anthropic().messages.create(
        model="claude-haiku-5-5", max_tokens=1000,
        system="Answer only from these invoice records. Say if the answer is not there.\n"
               + json.dumps([dict(r) for r in rows]),
        messages=[{"role": "user", "content": q.question[:500]}])
    return {"answer": "".join(b.text for b in reply.content if b.type == "text")}
