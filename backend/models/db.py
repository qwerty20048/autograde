"""
AutoGrade — SQLite Models
Lightweight persistent storage using Python's built-in sqlite3.
"""

import sqlite3
import json
import os

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../data/autograde.db")


def get_conn():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    return conn


def init_db():
    with get_conn() as conn:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS rubrics (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT NOT NULL,
                description TEXT,
                questions   TEXT NOT NULL,   -- JSON array
                created_at  DATETIME DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS submissions (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                rubric_id    INTEGER REFERENCES rubrics(id),
                student_name TEXT NOT NULL,
                answers      TEXT NOT NULL,   -- JSON array
                results      TEXT NOT NULL,   -- JSON array of grade objects
                total_score  REAL NOT NULL,
                max_score    REAL NOT NULL,
                percentage   REAL NOT NULL,
                letter_grade TEXT NOT NULL,
                graded_at    DATETIME DEFAULT CURRENT_TIMESTAMP
            );
        """)
    print(f"Database initialised at {DB_PATH}")


#  Rubric CRUD 

def create_rubric(title: str, description: str, questions: list) -> dict:
    with get_conn() as conn:
        cur = conn.execute(
            "INSERT INTO rubrics (title, description, questions) VALUES (?,?,?)",
            (title, description, json.dumps(questions))
        )
        return get_rubric(cur.lastrowid)


def get_rubric(rubric_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM rubrics WHERE id=?", (rubric_id,)).fetchone()
        if not row: return None
        d = dict(row)
        d["questions"] = json.loads(d["questions"])
        return d


def list_rubrics() -> list:
    with get_conn() as conn:
        rows = conn.execute("SELECT id, title, description, created_at FROM rubrics ORDER BY created_at DESC").fetchall()
        return [dict(r) for r in rows]


def delete_rubric(rubric_id: int):
    with get_conn() as conn:
        conn.execute("DELETE FROM rubrics WHERE id=?", (rubric_id,))


#  Submission CRUD 

def save_submission(rubric_id, student_name, answers, results, total, max_s, pct, letter):
    with get_conn() as conn:
        cur = conn.execute(
            """INSERT INTO submissions
               (rubric_id, student_name, answers, results, total_score, max_score, percentage, letter_grade)
               VALUES (?,?,?,?,?,?,?,?)""",
            (rubric_id, student_name, json.dumps(answers), json.dumps(results), total, max_s, pct, letter)
        )
        return get_submission(cur.lastrowid)


def get_submission(sub_id: int) -> dict | None:
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM submissions WHERE id=?", (sub_id,)).fetchone()
        if not row: return None
        d = dict(row)
        d["answers"] = json.loads(d["answers"])
        d["results"] = json.loads(d["results"])
        return d


def list_submissions(rubric_id: int | None = None) -> list:
    with get_conn() as conn:
        if rubric_id:
            rows = conn.execute(
                "SELECT * FROM submissions WHERE rubric_id=? ORDER BY graded_at DESC", (rubric_id,)
            ).fetchall()
        else:
            rows = conn.execute("SELECT * FROM submissions ORDER BY graded_at DESC").fetchall()
        out = []
        for r in rows:
            d = dict(r)
            d["answers"] = json.loads(d["answers"])
            d["results"] = json.loads(d["results"])
            out.append(d)
        return out


def rubric_stats(rubric_id: int) -> dict:
    with get_conn() as conn:
        row = conn.execute("""
            SELECT COUNT(*) as count,
                   AVG(percentage) as avg_pct,
                   MAX(percentage) as max_pct,
                   MIN(percentage) as min_pct
            FROM submissions WHERE rubric_id=?
        """, (rubric_id,)).fetchone()
        return dict(row) if row else {}
