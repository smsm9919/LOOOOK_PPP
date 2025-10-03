
import os
from contextlib import contextmanager
from sqlalchemy import create_engine, text
from sqlalchemy.pool import QueuePool

DB_URL = os.getenv("DATABASE_URL")
if DB_URL:
    if "sslmode=" not in DB_URL:
        DB_URL += ("&" if "?" in DB_URL else "?") + "sslmode=require"
else:
    DB_URL = "sqlite:///flow_market.db"

engine = create_engine(
    DB_URL,
    poolclass=QueuePool,
    pool_size=int(os.getenv("DB_POOL_SIZE", "5")),
    max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "5")),
    pool_pre_ping=True,
    future=True,
)

@contextmanager
def get_conn():
    conn = engine.connect()
    try:
        yield conn
    finally:
        conn.close()

def bootstrap_schema():
    with get_conn() as c:
        try:
            c.execute(text('CREATE EXTENSION IF NOT EXISTS "uuid-ossp";'))
        except Exception:
            pass
        ddl = """
        CREATE TABLE IF NOT EXISTS products (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            price NUMERIC(18,6) NOT NULL DEFAULT 0,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );
        """
        c.execute(text(ddl))
        c.commit()

def _gen_id():
    import uuid
    return str(uuid.uuid4())

def add_product(name: str, price: float, image_url=None) -> str:
    sql = text("INSERT INTO products (id, name, price, image_url) VALUES (:i, :n, :p, :u);")
    pid = _gen_id()
    with get_conn() as c:
        c.execute(sql, {"i": pid, "n": name, "p": price, "u": image_url})
        c.commit()
    return pid

def list_products(limit: int = 100) -> list:
    sql = text("SELECT id, name, price, image_url, created_at FROM products ORDER BY created_at DESC LIMIT :l;")
    with get_conn() as c:
        rows = c.execute(sql, {"l": limit}).mappings().all()
        return [dict(r) for r in rows]

def get_product(pid: str):
    sql = text("SELECT id, name, price, image_url, created_at FROM products WHERE id = :id;")
    with get_conn() as c:
        row = c.execute(sql, {"id": pid}).mappings().first()
        return dict(row) if row else None

def delete_product(pid: str) -> int:
    sql = text("DELETE FROM products WHERE id = :id;")
    with get_conn() as c:
        res = c.execute(sql, {"id": pid})
        c.commit()
        return res.rowcount
