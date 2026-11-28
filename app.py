#import os
import sqlite3
from flask import Flask, request, jsonify, g
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # разрешает запросы от фронтенда с другого адреса

DB = os.environ.get("SCHOOL_DB", "school.db")


# ---------- вспомогательное ----------

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(exc):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def error(code, message, status):
    # единый формат ошибок для всех ручек
    return jsonify({"error": {"code": code, "message": message}}), status


# ---------- вход ----------

@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    login_, password = data.get("login"), data.get("password")
    if not login_ or not password:
        return error("validation_error", "Нужны поля login и password", 400)

    db = get_db()
    user = db.execute(
        "SELECT * FROM users WHERE login=? AND password=?", (login_, password)
    ).fetchone()
    if user is None:
        return error("auth_error", "Неверный логин или пароль", 401)

    return jsonify({"user": {"id": user["id"], "name": user["name"], "role": user["role"]}})


# ---------- неделя ученика одним JSON ----------

@app.get("/api/week")
def week():
    student_id = request.args.get("student_id", type=int)
    if student_id is None:
        return error("validation_error", "Нужен параметр student_id", 400)

    db = get_db()
    ok = db.execute("SELECT 1 FROM users WHERE id=? AND role='student'", (student_id,)).fetchone()
    if not ok:
        return error("not_found", "Ученик не найден", 404)

    rows = db.execute(
        """SELECT l.id, l.day, l.start_time, l.subject, l.room,
                  h.id AS hw_id, h.text AS hw_text, h.done AS hw_done, gr.value AS grade
           FROM lessons l
           LEFT JOIN homeworks h ON h.lesson_id = l.id AND h.user_id = l.user_id
           LEFT JOIN grades  gr ON gr.lesson_id = l.id AND gr.user_id = l.user_id
           WHERE l.user_id = ?
           ORDER BY l.day, l.start_time""",
        (student_id,),
    ).fetchall()

    days = {d: {"day": d, "lessons": []} for d in range(1, 6)}
    for row in rows:
        lesson = {
            "id": row["id"],
            "subject": row["subject"],
            "start_time": row["start_time"],
            "room": row["room"],
            "homework": None,
            "grade": row["grade"],
        }
        if row["hw_id"] is not None:
            lesson["homework"] = {
                "id": row["hw_id"],
                "text": row["hw_text"],
                "done": bool(row["hw_done"]),
            }
        days[row["day"]]["lessons"].append(lesson)

    return jsonify({"days": [days[d] for d in sorted(days)]})


# ---------- создание ДЗ (учитель) ----------

@app.post("/api/homework")
def create_homework():
    data = request.get_json(silent=True) or {}
    lesson_id = data.get("lesson_id")
    student_id = data.get("student_id")
    text = (data.get("text") or "").strip()

    if not lesson_id or not student_id:
        return error("validation_error", "Нужны поля lesson_id и student_id", 400)
    if not text:
        return error("validation_error", "Текст ДЗ не может быть пустым", 400)

    db = get_db()
    lesson = db.execute("SELECT * FROM lessons WHERE id=?", (lesson_id,)).fetchone()
    if lesson is None:
        return error("not_found", "Урок не найден", 404)
    if lesson["user_id"] != student_id:
        return error("validation_error", "Урок принадлежит другому ученику", 400)

    cur = db.execute(
        "INSERT INTO homeworks (user_id, lesson_id, text, done) VALUES (?, ?, ?, 0)",
        (student_id, lesson_id, text),
    )
    db.commit()
    return jsonify({
        "id": cur.lastrowid, "lesson_id": lesson_id,
        "student_id": student_id, "text": text, "done": False,
    }), 201


# ---------- отметка «ДЗ выполнено» ----------

@app.post("/api/homework/<int:hw_id>/done")
def mark_done(hw_id):
    data = request.get_json(silent=True) or {}
    if "done" not in data:
        return error("validation_error", "Нужно поле done", 400)

    db = get_db()
    hw = db.execute("SELECT * FROM homeworks WHERE id=?", (hw_id,)).fetchone()
    if hw is None:
        return error("not_found", "ДЗ не найдено", 404)

    done = 1 if data["done"] else 0
    db.execute("UPDATE homeworks SET done=? WHERE id=?", (done, hw_id))
    db.commit()
    return jsonify({"id": hw_id, "text": hw["text"], "done": bool(data["done"])})


# ---------- выставление оценки (учитель) ----------

@app.post("/api/grades")
def add_grade():
    data = request.get_json(silent=True) or {}
    lesson_id = data.get("lesson_id")
    student_id = data.get("student_id")
    value = data.get("value")

    if lesson_id is None or student_id is None or value is None:
        return error("validation_error", "Нужны поля lesson_id, student_id и value", 400)
    if not isinstance(value, int) or not 2 <= value <= 5:
        return error("validation_error", "Оценка должна быть целым числом от 2 до 5", 400)

    db = get_db()
    lesson = db.execute("SELECT * FROM lessons WHERE id=?", (lesson_id,)).fetchone()
    if lesson is None:
        return error("not_found", "Урок не найден", 404)

    cur = db.execute(
        "INSERT INTO grades (user_id, lesson_id, value) VALUES (?, ?, ?)",
        (student_id, lesson_id, value),
    )
    db.commit()
    return jsonify({
        "id": cur.lastrowid, "lesson_id": lesson_id,
        "student_id": student_id, "value": value,
    }), 201


# ---------- список учеников (для учителя) ----------

@app.get("/api/students")
def students():
    db = get_db()
    rows = db.execute("SELECT id, name, login FROM users WHERE role='student'").fetchall()
    return jsonify([dict(r) for r in rows])


if __name__ == "__main__":
    app.run(debug=True)
