from aivideo import db


def test_new_jobs_record_explicit_contract_versions(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "_DB_PATH", str(tmp_path / "jobs.sqlite3"))
    db.init_db()
    db.create_job("0123456789", state="queued")
    job = db.get_job("0123456789")
    assert job["job_request_version"] == db.JOB_REQUEST_CONTRACT_VERSION
    assert job["design_contract_version"] == db.DESIGN_CONTRACT_VERSION
    with db._conn() as connection:
        assert {row[0] for row in connection.execute("SELECT version FROM schema_migrations")} == {1, 2}


def test_existing_job_schema_is_upgraded_without_losing_rows(tmp_path, monkeypatch):
    monkeypatch.setattr(db, "_DB_PATH", str(tmp_path / "old.sqlite3"))
    with db._conn() as connection:
        connection.execute("""CREATE TABLE jobs (
            id TEXT PRIMARY KEY, state TEXT, status TEXT, format TEXT, length TEXT,
            style TEXT, quality TEXT, engine TEXT, topic TEXT, source_hash TEXT,
            created_at TEXT, updated_at TEXT, result_json TEXT, traceback TEXT, request_json TEXT
        )""")
        connection.execute("""INSERT INTO jobs
            (id, state, status, format, length, style, quality, engine, created_at, updated_at)
            VALUES ('0123456789', 'done', 'Ready', 'deep_dive', 'default', 'auto', 'standard', 'local', 'old', 'old')""")
    db.init_db()
    job = db.get_job("0123456789")
    assert job["created_at"] == "old"
    assert job["job_request_version"] == 1
    assert job["design_contract_version"] == 1
