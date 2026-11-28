DROP TABLE IF EXISTS users;
DROP TABLE IF EXISTS lessons;
DROP TABLE IF EXISTS homeworks;
DROP TABLE IF EXISTS grades;

CREATE TABLE users (
    id       INTEGER PRIMARY KEY AUTOINCREMENT,
    login    TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    name     TEXT NOT NULL,
    role     TEXT NOT NULL CHECK (role IN ('teacher', 'student'))
);

CREATE TABLE lessons (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id    INTEGER NOT NULL,   -- чьё расписание (ученика)
    day        INTEGER NOT NULL,   -- 1 = понедельник ... 5 = пятница
    start_time TEXT NOT NULL,      -- '08:30'
    subject    TEXT NOT NULL,
    room       TEXT NOT NULL
);

CREATE TABLE homeworks (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id   INTEGER NOT NULL,   -- какому ученику задано
    lesson_id INTEGER NOT NULL,
    text      TEXT NOT NULL,
    done      INTEGER NOT NULL DEFAULT 0,  -- 0 = не сделано, 1 = сделано
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
);

CREATE TABLE grades (
    id        INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id   INTEGER NOT NULL,   -- кому поставили
    lesson_id INTEGER NOT NULL,
    value     INTEGER NOT NULL CHECK (value BETWEEN 2 AND 5),
    FOREIGN KEY (lesson_id) REFERENCES lessons(id)
);
