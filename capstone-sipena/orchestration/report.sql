-- Reference schema for a clean, disposable PostgreSQL database.
CREATE SCHEMA IF NOT EXISTS ops;
CREATE SCHEMA IF NOT EXISTS bronze;
CREATE SCHEMA IF NOT EXISTS silver;
CREATE SCHEMA IF NOT EXISTS gold;

CREATE TABLE IF NOT EXISTS ops.ktp_scans (
    snapshot_id text PRIMARY KEY CHECK (snapshot_id ~ '^[0-9a-f]{24}$'),
    step text NOT NULL CHECK (step IN ('queued_bronze','running_bronze','bronze',
        'queued_silver','running_silver','silver','checked','published','digested','confirmed','failed')),
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    execution_id text UNIQUE CHECK (execution_id ~ '^[1-9][0-9]{0,17}$'),
    CHECK ((step='confirmed') = (execution_id IS NOT NULL))
);
CREATE INDEX IF NOT EXISTS ktp_scans_created ON ops.ktp_scans(created_at DESC);
CREATE TABLE IF NOT EXISTS bronze.ktp_inventory (
    snapshot_id text PRIMARY KEY REFERENCES ops.ktp_scans,
    totals jsonb NOT NULL,
    captured_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS silver.ktp_checks (
    snapshot_id text PRIMARY KEY REFERENCES bronze.ktp_inventory,
    totals jsonb NOT NULL,
    checked_at timestamptz NOT NULL DEFAULT now()
);
CREATE TABLE IF NOT EXISTS gold.ktp_verified (
    snapshot_id text PRIMARY KEY REFERENCES silver.ktp_checks,
    total integer NOT NULL CHECK (total > 0),
    verified integer NOT NULL CHECK (verified >= 0),
    waiting_hr integer NOT NULL CHECK (waiting_hr >= 0),
    needs_review integer NOT NULL CHECK (needs_review >= 0),
    published_at timestamptz NOT NULL DEFAULT now(),
    CHECK (total = verified + waiting_hr + needs_review)
);
