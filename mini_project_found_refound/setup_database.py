from datetime import date, timedelta
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).parent / "campusx.db"


def setup_database() -> None:
  today = date.today()
  conn = sqlite3.connect(DB_PATH)
  cur = conn.cursor()

  cur.executescript("""
        DROP TABLE IF EXISTS enrollments;
        DROP TABLE IF EXISTS courses;
        DROP TABLE IF EXISTS students;

        CREATE TABLE students (
            student_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL
        );

        CREATE TABLE courses (
            course_id INTEGER PRIMARY KEY,
            title TEXT NOT NULL,
            price INTEGER NOT NULL
        );

        CREATE TABLE enrollments (
            enrollment_id INTEGER PRIMARY KEY,
            student_id INTEGER NOT NULL,
            course_id INTEGER NOT NULL,
            purchase_date TEXT NOT NULL,
            amount_paid INTEGER NOT NULL,
            completion_pct REAL NOT NULL,
            status TEXT NOT NULL,
            refund_reason TEXT,
            FOREIGN KEY (student_id) REFERENCES students (student_id),
            FOREIGN KEY (course_id) REFERENCES courses (course_id)
        );
        """)

  students = [
      (1, "Rahul Sharma", "rahul@example.com"),
      (2, "Priya Verma", "priya@example.com"),
      (3, "Aman Gupta", "aman@example.com"),
      (4, "Neha Singh", "neha@example.com"),
      (5, "Vikram Mehta", "vikram@example.com"),
  ]
  cur.executemany("INSERT INTO students VALUES (?, ?, ?)", students)

  courses = [
      (1, "Google ADK", 1499),
      (2, "LLMOps", 1999),
      (3, "Advanced RAG", 2499),
  ]
  cur.executemany("INSERT INTO courses VALUES (?, ?, ?)", courses)

  enrollments = [
      (
          1,
          1,
          1,
          (today - timedelta(days=2)).isoformat(),
          1499,
          15.0,
          "active",
          None,
      ),
      (
          2,
          1,
          2,
          (today - timedelta(days=10)).isoformat(),
          1999,
          5.0,
          "active",
          None,
      ),
      (
          3,
          2,
          1,
          (today - timedelta(days=3)).isoformat(),
          1499,
          35.0,
          "active",
          None,
      ),
      (
          4,
          2,
          3,
          (today - timedelta(days=1)).isoformat(),
          2499,
          10.0,
          "active",
          None,
      ),
      (
          5,
          3,
          2,
          (today - timedelta(days=4)).isoformat(),
          1999,
          12.0,
          "active",
          None,
      ),
      (
          6,
          3,
          3,
          (today - timedelta(days=14)).isoformat(),
          2499,
          8.0,
          "active",
          None,
      ),
      (
          7,
          4,
          1,
          (today - timedelta(days=5)).isoformat(),
          1499,
          0.0,
          "active",
          None,
      ),
      (
          8,
          4,
          2,
          (today - timedelta(days=20)).isoformat(),
          1999,
          50.0,
          "active",
          None,
      ),
      (
          9,
          5,
          3,
          (today - timedelta(days=6)).isoformat(),
          2499,
          18.0,
          "refund_requested",
          "Schedule conflict",
      ),
      (
          10,
          5,
          1,
          (today - timedelta(days=15)).isoformat(),
          1499,
          80.0,
          "refunded",
          "Duplicate purchase",
      ),
  ]
  cur.executemany(
      "INSERT INTO enrollments VALUES (?, ?, ?, ?, ?, ?, ?, ?)", enrollments
  )

  conn.commit()
  conn.close()
  print(f"Database created at {DB_PATH}")


if __name__ == "__main__":
  setup_database()
