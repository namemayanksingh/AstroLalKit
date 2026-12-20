"""Apply the checked-in PostgreSQL schema migration to an explicitly supplied DATABASE_URL.
Never prints the connection string or row/profile contents. Run with Railway/Neon env only."""
import os, hashlib
from pathlib import Path

def main():
    url = os.environ.get('DATABASE_URL', '')
    if not url.startswith(('postgresql://', 'postgres://')):
        raise SystemExit('FAIL CLOSED: DATABASE_URL must be a Postgres URL in the deployment secret store.')
    sql_path = Path(__file__).parent / 'migrations' / '001_initial_postgres.sql'
    sql = sql_path.read_text(encoding='utf-8')
    print('Migration:', sql_path.name, 'sha256:', hashlib.sha256(sql.encode()).hexdigest())
    import psycopg
    with psycopg.connect(url, connect_timeout=10) as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            cur.execute("SELECT version FROM schema_migrations ORDER BY version")
            versions = [row[0] for row in cur.fetchall()]
            cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema='public' AND table_type='BASE TABLE'")
            tables = sorted(row[0] for row in cur.fetchall())
    expected = {'users','sessions','profiles','family','reports','orders','webhook_events','audit','whatsapp_delivery_manifest','schema_migrations'}
    if not expected.issubset(set(tables)) or '001_initial_postgres' not in versions:
        raise SystemExit('Migration incomplete: schema verification failed.')
    print('PASS: PostgreSQL migration committed and schema verified.')
    print('Version(s):', ', '.join(versions))
    print('Tables:', ', '.join(tables))

if __name__ == '__main__':
    main()
