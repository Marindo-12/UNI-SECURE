from pathlib import Path
import sqlite3
from flask import Flask, render_template, g

BASE_DIR = Path(__file__).resolve().parent
DATABASE = BASE_DIR / "instance" / "uni_secure.db"

app = Flask(__name__)
app.config["SECRET_KEY"] = "change-this-development-secret"


def get_db():
    if "db" not in g:
        DATABASE.parent.mkdir(exist_ok=True)
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
        # Enforce foreign-key constraints for this connection.
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def close_db(exception=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Create the demo schema and insert fictional data once."""
    DATABASE.parent.mkdir(exist_ok=True)
    db = sqlite3.connect(DATABASE)
    db.execute("PRAGMA foreign_keys = ON")

    schema = (BASE_DIR / "schema.sql").read_text(encoding="utf-8")
    db.executescript(schema)

    user_count = db.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if user_count == 0:
        # Fictional accounts. Password hashing and login are implemented
        # in the authentication step; these rows are demo identities only.
        db.executemany(
            "INSERT INTO users (username, role, email) VALUES (?, ?, ?)",
            [
                ("admin.demo", "admin", "admin@example.test"),
                ("prof.demo", "professor", "prof@example.test"),
                ("student.demo", "student", "student@example.test"),
            ],
        )
        db.executemany(
            """INSERT INTO students (student_number, first_name, last_name, program)
               VALUES (?, ?, ?, ?)""",
            [
                ("STU-1001", "Sara", "Amrani", "Informatique"),
                ("STU-1002", "Yassine", "Bennani", "Réseaux"),
                ("STU-1003", "Meriem", "Alaoui", "Informatique"),
                ("STU-1004", "Adam", "Idrissi", "Data Science"),
            ],
        )
        db.executemany(
            """INSERT INTO grades (student_id, subject, grade, professor_username)
               VALUES (?, ?, ?, ?)""",
            [
                (1, "Bases de données", 16.5, "prof.demo"),
                (2, "Réseaux", 14.0, "prof.demo"),
                (3, "Bases de données", 18.0, "prof.demo"),
                (4, "Python", 15.0, "prof.demo"),
            ],
        )
        db.executemany(
            """INSERT INTO audit_logs (username, action, status, details)
               VALUES (?, ?, ?, ?)""",
            [
                ("admin.demo", "Initialisation de la base", "SUCCESS", "Données fictives créées"),
                ("prof.demo", "Consultation des notes", "SUCCESS", "Consultation de démonstration"),
                ("student.demo", "Connexion", "SUCCESS", "Compte étudiant de démonstration"),
            ],
        )
        db.commit()
    db.close()


@app.route("/")
def dashboard():
    db = get_db()
    stats = {
        "users": db.execute("SELECT COUNT(*) FROM users").fetchone()[0],
        "students": db.execute("SELECT COUNT(*) FROM students").fetchone()[0],
        "grades": db.execute("SELECT COUNT(*) FROM grades").fetchone()[0],
        "alerts": db.execute(
            "SELECT COUNT(*) FROM audit_logs WHERE status = 'BLOCKED'"
        ).fetchone()[0],
    }
    students = db.execute(
        """SELECT s.student_number, s.first_name, s.last_name, s.program,
                  COUNT(g.id) AS grade_count,
                  ROUND(AVG(g.grade), 2) AS average_grade
           FROM students s
           LEFT JOIN grades g ON g.student_id = s.id
           GROUP BY s.id
           ORDER BY s.id"""
    ).fetchall()
    logs = db.execute(
        """SELECT username, action, status, created_at
           FROM audit_logs ORDER BY id DESC LIMIT 5"""
    ).fetchall()
    return render_template("index.html", stats=stats, students=students, logs=logs)


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
