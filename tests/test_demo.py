"""Demo mode: fake data fills an empty DB once, and outside services are blocked."""

from datetime import date

from fastapi.testclient import TestClient

from app import db, demo


def test_seed_fills_empty_db_once(tmp_path):
    conn = db.connect(tmp_path / "demo.db")
    assert demo.seed(conn, date(2026, 12, 22)) is True
    assert conn.execute("SELECT COUNT(*) FROM strong_sets").fetchone()[0] > 100
    assert conn.execute("SELECT COUNT(*) FROM garmin_sleep").fetchone()[0] == demo.WEEKS * 7 + 1
    assert demo.seed(conn, date(2026, 12, 22)) is False          # never touches existing data


def test_seed_has_no_deadlifts(tmp_path):
    conn = db.connect(tmp_path / "demo.db")
    demo.seed(conn, date(2026, 12, 22))
    names = [r[0].lower() for r in conn.execute("SELECT DISTINCT exercise FROM strong_sets")]
    assert not any("deadlift" in n for n in names)


def test_demo_blocks_outside_services(tmp_path, monkeypatch):
    monkeypatch.setenv("DEMO_MODE", "true")
    monkeypatch.setenv("COACH_DB", str(tmp_path / "demo.db"))
    from app.main import app
    client = TestClient(app)
    for path in ("/api/sync", "/api/coach/review", "/api/coach/ask", "/api/watch/send"):
        assert client.post(path).status_code == 403
    assert client.get("/api/health").status_code == 200
