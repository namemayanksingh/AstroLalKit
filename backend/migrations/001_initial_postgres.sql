-- AstroLalKit / Lal Kitab Lens PostgreSQL baseline. Idempotent staging migration.
-- Birth/intake payloads remain application-encrypted Fernet bytes; never store plaintext.
CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, applied_at BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS users (id TEXT PRIMARY KEY, phone_hash TEXT UNIQUE, phone_enc BYTEA, created BIGINT, password_hash TEXT, pin_hash TEXT);
CREATE TABLE IF NOT EXISTS sessions (id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), device TEXT, created BIGINT, expires BIGINT, revoked SMALLINT NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS sessions_user_expiry_idx ON sessions(user_id, expires);
CREATE TABLE IF NOT EXISTS profiles (id TEXT PRIMARY KEY, owner_id TEXT NOT NULL REFERENCES users(id), member_id TEXT REFERENCES users(id), consent SMALLINT NOT NULL DEFAULT 0, birth_enc BYTEA, created BIGINT, deleted SMALLINT NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS profiles_owner_created_idx ON profiles(owner_id, created);
CREATE INDEX IF NOT EXISTS profiles_member_idx ON profiles(member_id);
CREATE TABLE IF NOT EXISTS family (id TEXT PRIMARY KEY, owner_id TEXT NOT NULL REFERENCES users(id), invite_phone_hash TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('member','view')), consent SMALLINT NOT NULL DEFAULT 0, member_id TEXT REFERENCES users(id), created BIGINT, revoked SMALLINT NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS family_owner_active_idx ON family(owner_id, revoked);
CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, profile_id TEXT NOT NULL REFERENCES profiles(id), owner_id TEXT NOT NULL REFERENCES users(id), order_id TEXT, free SMALLINT NOT NULL DEFAULT 0, status TEXT NOT NULL, path TEXT, created BIGINT, object_key TEXT, sha256 TEXT, size_bytes BIGINT);
CREATE INDEX IF NOT EXISTS reports_profile_created_idx ON reports(profile_id, created);
CREATE INDEX IF NOT EXISTS reports_owner_status_idx ON reports(owner_id, status);
CREATE TABLE IF NOT EXISTS orders (id TEXT PRIMARY KEY, user_id TEXT NOT NULL REFERENCES users(id), report_id TEXT NOT NULL REFERENCES reports(id), tier TEXT NOT NULL, amount BIGINT NOT NULL CHECK(amount > 0), currency TEXT NOT NULL DEFAULT 'INR', status TEXT NOT NULL, created BIGINT, refunded SMALLINT NOT NULL DEFAULT 0, provider_order_id TEXT UNIQUE, provider_payment_id TEXT UNIQUE, provider_status TEXT);
CREATE INDEX IF NOT EXISTS orders_user_created_idx ON orders(user_id, created);
CREATE TABLE IF NOT EXISTS webhook_events (id TEXT PRIMARY KEY, body_hash TEXT NOT NULL, state TEXT NOT NULL, created BIGINT NOT NULL);
CREATE TABLE IF NOT EXISTS audit (id TEXT PRIMARY KEY, actor TEXT, action TEXT NOT NULL, target TEXT, result TEXT, created BIGINT NOT NULL);
CREATE INDEX IF NOT EXISTS audit_actor_created_idx ON audit(actor, created DESC);
CREATE TABLE IF NOT EXISTS whatsapp_delivery_manifest (id TEXT PRIMARY KEY, owner_id TEXT NOT NULL REFERENCES users(id), report_id TEXT NOT NULL REFERENCES reports(id), consent SMALLINT NOT NULL, status TEXT NOT NULL, external_send SMALLINT NOT NULL DEFAULT 0, created BIGINT NOT NULL, opted_out SMALLINT NOT NULL DEFAULT 0);
INSERT INTO schema_migrations(version, applied_at) VALUES ('001_initial_postgres', EXTRACT(EPOCH FROM NOW())::BIGINT) ON CONFLICT (version) DO NOTHING;


CREATE TABLE IF NOT EXISTS email_delivery(id TEXT PRIMARY KEY,owner_id TEXT,report_id TEXT,email_hash TEXT,status TEXT,attempts INT DEFAULT 0,last_error TEXT,provider_id TEXT,created INT,updated INT,consent INT DEFAULT 1,recipient_enc BYTEA,UNIQUE(id));
ALTER TABLE email_delivery ADD COLUMN IF NOT EXISTS recipient_enc BYTEA;
