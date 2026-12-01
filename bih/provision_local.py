"""Explicit local provisioning; never connects to MyLeagueMan."""
import getpass
import psycopg
from psycopg import sql

def main():
    admin = input("PostgreSQL administrator role [postgres]: ").strip() or "postgres"
    password = getpass.getpass("Administrator password: ")
    with psycopg.connect(host="127.0.0.1", port=5434, dbname="postgres", user=admin, password=password, autocommit=True, connect_timeout=5) as conn:
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_roles WHERE rolname = %s", ("bih_app",))
            role_exists = cur.fetchone() is not None
            cur.execute("SELECT pg_get_userbyid(datdba) FROM pg_database WHERE datname = %s", ("bowlingintelligencehub",))
            existing = cur.fetchone()
            if existing and existing[0] != "bih_app":
                raise SystemExit("Existing database has unexpected owner; no changes made.")
            if role_exists:
                raise SystemExit("bih_app already exists; inspect existing provisioning before proceeding.")
            if input("Create dedicated BIH role and database? Type YES: ") != "YES":
                return
            secret = getpass.getpass("New BIH application password: ")
            if not secret or secret != getpass.getpass("Confirm BIH password: "):
                raise SystemExit("Passwords empty or mismatched.")
            cur.execute(sql.SQL("CREATE ROLE bih_app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION PASSWORD {}").format(sql.Literal(secret)))
            try:
                cur.execute("CREATE DATABASE bowlingintelligencehub OWNER bih_app")
            except Exception:
                print("Role created but database creation failed; inspect before retrying.")
                raise
            cur.execute("REVOKE CONNECT ON DATABASE bowlingintelligencehub FROM PUBLIC")
    print("BIH database and role created. Configure DATABASE_URL separately.")

if __name__ == "__main__":
    main()
