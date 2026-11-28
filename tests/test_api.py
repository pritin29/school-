import app as app_module
import sqlite3
import pytest
import app
# Теперь в тестах везде, где было app_module.что_то(), пиши app.что_то()
import seed as seed_module


@pytest.fixture()
def client(tmp_path):
    db_path = tmp_path / "test.db"
    conn = sqlite3.connect(db_path)
    seed_module.create_tables(conn)
    seed_module.seed(conn)
    conn.close()
    app_module.DB = str(db_path)
    app_module.app.config["TESTING"] = True
    with app_module.app.test_client() as c:
        yield c


def test_login_wrong_password(client):
    r = client.post("/api/login", json={"login": "ivan", "password": "wrong"})
    assert r.status_code == 401


def test_grade_out_of_range(client):
    r = client.post("/api/grades", json={"lesson_id": 1, "student_id": 2, "value": 1})
    assert r.status_code == 400


def test_empty_homework(client):
    r = client.post("/api/homework", json={"lesson_id": 1, "student_id": 2, "text": "   "})
    assert r.status_code == 400


def test_week_returns_five_days(client):
    r = client.get("/api/week?student_id=2")
    assert r.status_code == 200
    assert len(r.get_json()["days"]) == 5
