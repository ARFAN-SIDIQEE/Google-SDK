from datetime import date
from pathlib import Path
import sqlite3

DB_PATH = Path(__file__).parent / "campusx.db"
REFUND_WINDOW_DAYS = 7
MAX_COMPLETION_PCT = 20.0


def _get_connection() -> sqlite3.Connection:
  conn = sqlite3.connect(DB_PATH)
  conn.row_factory = sqlite3.Row
  return conn


def identify_student(email: str) -> dict:
  """Find a student record in the database using their registered email address."""
  with _get_connection() as conn:
    row = conn.execute(
        "SELECT student_id, name, email FROM students WHERE LOWER(email) ="
        " LOWER(?)",
        (email.strip(),),
    ).fetchone()

  if not row:
    return {
        "status": "not_found",
        "message": f"No student found with email {email}.",
    }

  return {
      "status": "success",
      "student_id": row["student_id"],
      "name": row["name"],
      "email": row["email"],
  }


def get_my_enrollments(email: str) -> dict:
  """Return all course enrollments for a student given their registered email address."""
  with _get_connection() as conn:
    rows = conn.execute(
        """
            SELECT e.enrollment_id, c.title AS course_title, e.purchase_date,
                   e.amount_paid, e.completion_pct, e.status, e.refund_reason
            FROM enrollments e
            JOIN students s ON s.student_id = e.student_id
            JOIN courses c ON c.course_id = e.course_id
            WHERE LOWER(s.email) = LOWER(?)
            ORDER BY e.enrollment_id
            """,
        (email.strip(),),
    ).fetchall()

  if not rows:
    return {
        "status": "not_found",
        "enrollments": [],
        "message": f"No enrollments found for {email}.",
    }

  return {
      "status": "success",
      "enrollments": [dict(r) for r in rows],
  }


def get_refund_policy() -> dict:
  """Return the CampusX course refund policy rules."""
  return {
      "status": "success",
      "window_days": REFUND_WINDOW_DAYS,
      "max_completion_pct": MAX_COMPLETION_PCT,
      "summary": (
          "Full refund is available within 7 days of purchase if course"
          " completion is strictly less than 20%."
      ),
  }


def check_refund_eligibility(email: str, enrollment_id: int) -> dict:
  """Check whether a specific course enrollment qualifies for a full refund."""
  with _get_connection() as conn:
    row = conn.execute(
        """
            SELECT e.enrollment_id, c.title AS course_title, e.purchase_date,
                   e.amount_paid, e.completion_pct, e.status
            FROM enrollments e
            JOIN students s ON s.student_id = e.student_id
            JOIN courses c ON c.course_id = e.course_id
            WHERE LOWER(s.email) = LOWER(?) AND e.enrollment_id = ?
            """,
        (email.strip(), enrollment_id),
    ).fetchone()

  if not row:
    return {
        "status": "not_found",
        "eligible": False,
        "reason": "Enrollment not found for this student email.",
    }

  if row["status"] != "active":
    return {
        "status": "success",
        "eligible": False,
        "current_status": row["status"],
        "reason": f"Enrollment status is already '{row['status']}'.",
    }

  days_since_purchase = (
      date.today() - date.fromisoformat(row["purchase_date"])
  ).days
  reasons = []
  if days_since_purchase > REFUND_WINDOW_DAYS:
    reasons.append("Purchase is outside the 7-day refund window.")
  if row["completion_pct"] >= MAX_COMPLETION_PCT:
    reasons.append("Course completion is 20% or higher.")

  return {
      "status": "success",
      "enrollment_id": row["enrollment_id"],
      "course_title": row["course_title"],
      "days_since_purchase": days_since_purchase,
      "completion_pct": row["completion_pct"],
      "refund_amount": row["amount_paid"] if not reasons else 0,
      "eligible": len(reasons) == 0,
      "reason": (
          "Eligible for full refund." if not reasons else " ".join(reasons)
      ),
  }


def request_refund(enrollment_id: int, reason: str) -> dict:
  """Save a refund request in the database by updating status to refund_requested."""
  cleaned_reason = reason.strip()
  if not cleaned_reason:
    return {
        "status": "error",
        "message": "A non-empty refund reason is required.",
    }

  with _get_connection() as conn:
    cur = conn.execute(
        """
            UPDATE enrollments
            SET status = 'refund_requested', refund_reason = ?
            WHERE enrollment_id = ? AND status = 'active'
            """,
        (cleaned_reason, enrollment_id),
    )
    conn.commit()

  if cur.rowcount == 0:
    return {
        "status": "error",
        "message": (
            "Enrollment could not be updated (not found or not active)."
        ),
    }

  return {
      "status": "success",
      "enrollment_id": enrollment_id,
      "new_enrollment_status": "refund_requested",
      "refund_reason": cleaned_reason,
      "message": "Refund request saved in demo database (no real money moved).",
  }


def get_refund_status(email: str, enrollment_id: int) -> dict:
  """Check the current refund status (refund_requested or refunded) for an enrollment."""
  with _get_connection() as conn:
    row = conn.execute(
        """
            SELECT e.enrollment_id, c.title AS course_title, e.status, e.refund_reason, e.amount_paid
            FROM enrollments e
            JOIN students s ON s.student_id = e.student_id
            JOIN courses c ON c.course_id = e.course_id
            WHERE LOWER(s.email) = LOWER(?) AND e.enrollment_id = ?
            """,
        (email.strip(), enrollment_id),
    ).fetchone()

  if not row:
    return {
        "status": "not_found",
        "message": "No matching enrollment found for this email.",
    }

  return {
      "status": "success",
      "enrollment_id": row["enrollment_id"],
      "course_title": row["course_title"],
      "enrollment_status": row["status"],
      "refund_reason": row["refund_reason"],
      "amount_paid": row["amount_paid"],
  }
