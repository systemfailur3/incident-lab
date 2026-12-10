import os
import psycopg

from fastapi import FastAPI
from pydantic import BaseModel
from prometheus_fastapi_instrumentator import Instrumentator

DB = os.environ["DATABASE_URL"]
app = FastAPI()
Instrumentator().instrument(app).expose(app)


@app.on_event("startup")
def init_db():
    with psycopg.connect(DB) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS orders (
                id SERIAL PRIMARY KEY,
                ITEM TEXT NOT NULL,
                qty INT NOT NULL,
                created_at TIMESTAMPTZ DEFAULT now()
            )
        """)

@app.get("/health") 
def health():
    return {"status": "ok"}

@app.get("/orders")
def get_orders():
    with psycopg.connect(DB) as conn:
        rows = conn.execute(
            "SELECT id, item, qty, created_at FROM orders ORDER BY id DESC"
        ).fetchall()
    return [{"id": r[0], "item": r[1], "qty": r[2], "created_at": r[3]} for r in rows]

class Order(BaseModel):
    item: str
    qty: int

@app.post("/orders")
def create_order(order: Order):
    with psycopg.connect(DB) as conn:
        row = conn.execute(
            "INSERT INTO orders (item, qty) VALUES (%s, %s) RETURNING id",
            (order.item, order.qty),
        ).fetchone()
    return {"id": row[0]}