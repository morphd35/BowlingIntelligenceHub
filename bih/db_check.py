"""Read-only verification of the BIH database connection."""
import os
import psycopg


def main():
    url = os.environ.get('DATABASE_URL')
    if not url:
        raise SystemExit('DATABASE_URL is required')
    with psycopg.connect(url, connect_timeout=5) as conn:
        with conn.cursor() as cur:
            cur.execute('SELECT current_database(), current_user, current_setting(\'server_version\')')
            database, role, version = cur.fetchone()
            if database != 'bowlingintelligencehub':
                raise SystemExit('Refusing non-BIH database')
            print(f'Database: {database}; role: {role}; PostgreSQL: {version}')


if __name__ == '__main__':
    main()
