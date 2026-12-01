"""Apply ordered, checksum-verified SQL migrations to BIH only."""
import hashlib
import os
from pathlib import Path
import psycopg

def main():
    url = os.environ.get("DATABASE_URL")
    if not url:
        raise SystemExit("DATABASE_URL is required")
    files = sorted(Path(__file__).with_name("migrations").glob("*.sql"))
    if not files:
        raise SystemExit("No migrations found")
    with psycopg.connect(url, connect_timeout=5) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT current_database(), current_user")
            if cur.fetchone() != ("bowlingintelligencehub", "bih_app"):
                raise SystemExit("Refusing unexpected database or role")
            cur.execute("SELECT pg_advisory_xact_lock(824612301)")
            cur.execute("CREATE TABLE IF NOT EXISTS schema_migrations (name text PRIMARY KEY, checksum text NOT NULL, applied_at timestamptz NOT NULL DEFAULT now())")
            cur.execute("SELECT name, checksum FROM schema_migrations")
            applied = dict(cur.fetchall())
            if set(applied) - {p.name for p in files}:
                raise RuntimeError("Applied migration missing from checkout")
            for p in files:
                body = p.read_bytes()
                checksum = hashlib.sha256(body.replace(b"\r\n", b"\n")).hexdigest()
                if p.name in applied:
                    if applied[p.name] != checksum:
                        raise RuntimeError(f"Migration checksum mismatch: {p.name}")
                    print(f"Already applied: {p.name}")
                    continue
                cur.execute(body.decode("utf-8"))
                cur.execute("INSERT INTO schema_migrations(name, checksum) VALUES (%s,%s)", (p.name, checksum))
                print(f"Prepared: {p.name}")
    print("Migration transaction committed")

if __name__ == "__main__":
    main()
