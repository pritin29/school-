import sqlite3
import pathlib


def create_tables(conn):
    conn.executescript(pathlib.Path("schema.sql").read_text(encoding="utf-8"))


def seed(conn):
    # --- пользователи ---
    users = [
        ("anna",  "12345", "Анна Сергеевна", "teacher"),
        ("ivan",  "12345", "Иван Петров",    "student"),
        ("maria", "12345", "Мария Смирнова", "student"),
    ]
    for login, password, name, role in users:
        conn.execute(
            "INSERT INTO users (login, password, name, role) VALUES (?, ?, ?, ?)",
            (login, password, name, role),
        )

    # --- расписание: 5 дней, 5 уроков в день ---
    schedule = {
        1: [("08:30", "Математика", "204"), ("09:25", "Русский язык", "112"),
            ("10:20", "Физика", "301"), ("11:20", "Английский", "215"),
            ("12:15", "Физкультура", "спортзал")],
        2: [("08:30", "Литература", "112"), ("09:25", "Алгебра", "204"),
            ("10:20", "Информатика", "402"), ("11:20", "История", "118"),
            ("12:15", "Биология", "303")],
        3: [("08:30", "Химия", "305"), ("09:25", "Математика", "204"),
            ("10:20", "География", "119"), ("11:20", "Английский", "215"),
            ("12:15", "ИЗО", "201")],
        4: [("08:30", "Русский язык", "112"), ("09:25", "Физика", "301"),
            ("10:20", "Алгебра", "204"), ("11:20", "ОБЖ", "126"),
            ("12:15", "Технология", "118")],
        5: [("08:30", "Литература", "112"), ("09:25", "Информатика", "402"),
            ("10:20", "История", "118"), ("11:20", "Биология", "303"),
            ("12:15", "Математика", "204")],
    }
    for student_id in (2, 3):  # Иван и Мария
        for day, lessons in schedule.items():
            for start_time, subject, room in lessons:
                conn.execute(
                    "INSERT INTO lessons (user_id, day, start_time, subject, room) VALUES (?, ?, ?, ?, ?)",
                    (student_id, day, start_time, subject, room),
                )

    # --- домашка: у каждого по 4 задания, первые два «выполнены» ---
    texts = [
        "Решить задачи №15–20 из учебника",
        "Выучить параграф 4, ответить на вопросы",
        "Написать сочинение по рассказу",
        "Подготовить доклад о планетах",
    ]
    for student_id in (2, 3):
        rows = conn.execute(
            "SELECT id FROM lessons WHERE user_id=? ORDER BY id", (student_id,)
        ).fetchall()
        for i, lesson_id in enumerate([rows[0][0], rows[5][0], rows[10][0], rows[20][0]]):
            conn.execute(
                "INSERT INTO homeworks (user_id, lesson_id, text, done) VALUES (?, ?, ?, ?)",
                (student_id, lesson_id, texts[i], 1 if i < 2 else 0),
            )

    # --- несколько оценок ---
    grades = [(2, 1, 5), (2, 7, 4), (2, 12, 5), (3, 2, 3), (3, 8, 5), (3, 22, 4)]
    for user_id, lesson_id, value in grades:
        conn.execute(
            "INSERT INTO grades (user_id, lesson_id, value) VALUES (?, ?, ?)",
            (user_id, lesson_id, value),
        )
    conn.commit()


if __name__ == "__main__":
    conn = sqlite3.connect("school.db")
    create_tables(conn)
    seed(conn)
    conn.close()
    print("База school.db создана и заполнена — готово!")
