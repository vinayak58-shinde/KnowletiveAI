
import sqlite3
import re
from pathlib import Path


class LeadCaptureAgent:

    def __init__(self):

        self.database_path = (
            Path(__file__).resolve().parent.parent
            / "database"
            / "knowletive.db"
        )

        self.database_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.create_database()

    def create_database(self):

        with sqlite3.connect(self.database_path) as conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS leads (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL,
                    phone TEXT NOT NULL,
                    education TEXT NOT NULL,
                    interest TEXT NOT NULL,
                    budget REAL,
                    status TEXT DEFAULT 'New'
                )
                
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS recommendation_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lead_id INTEGER NOT NULL,
                    course_name TEXT NOT NULL,
                    recommended_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (lead_id) REFERENCES leads(id)
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS lead_qualification (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lead_id INTEGER NOT NULL,
                    lead_score INTEGER,
                    lead_category TEXT,
                    recommended_action TEXT,
                    qualified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (lead_id) REFERENCES leads(id)
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS lead_status_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    lead_id INTEGER NOT NULL,
                    old_status TEXT,
                    new_status TEXT NOT NULL,
                    changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    notes TEXT,
                    FOREIGN KEY (lead_id) REFERENCES leads(id)
                )

            
            """)

    def validate_lead(self, student):

        required_fields = [
            "name",
            "email",
            "phone",
            "education",
            "interest"
        ]

        for field in required_fields:

            if not isinstance(student.get(field), str) or not student[field].strip():
                return False, f"Missing required field: {field}"

        email = student["email"].strip()

        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
            return False, "Invalid email address"

        phone = student["phone"].strip()

        if not re.fullmatch(r"\+?[0-9]{10,15}", phone):
            return False, "Invalid phone number"

        try:
            budget = student.get("budget")

            if budget is not None and budget != "":
                budget = float(budget)

                if budget < 0:
                    return False, "Budget cannot be negative"

        except (ValueError, TypeError):
            return False, "Budget must be a valid number"

        return True, "Lead information validated successfully"

    def capture_lead(self, student):

        is_valid, message = self.validate_lead(student)

        if not is_valid:
            return {
                "success": False,
                "message": message
            }

        email = student["email"].strip().lower()

        with sqlite3.connect(self.database_path) as conn:

            existing_lead = conn.execute("""
                SELECT id FROM leads
                WHERE LOWER(email) = ?
                ORDER BY id ASC
                LIMIT 1
            """, (email,)).fetchone()

            if existing_lead:

                return {
                    "success": True,
                    "duplicate": True,
                    "lead_id": existing_lead[0],
                    "message": "This student is already registered. Existing lead record found."
                }

            cursor = conn.execute("""
                INSERT INTO leads
                (name, email, phone, education, interest, budget)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                student["name"].strip(),
                email,
                student["phone"].strip(),
                student["education"].strip(),
                student["interest"].strip(),
                student.get("budget")
            ))

            lead_id = cursor.lastrowid

        return {
            "success": True,
            "duplicate": False,
            "lead_id": lead_id,
            "message": "Student lead captured successfully!"
        }
    
    def get_lead_by_email(self, email):

        email = email.strip().lower()

        with sqlite3.connect(self.database_path) as conn:

            conn.row_factory = sqlite3.Row

            lead = conn.execute("""
                SELECT *
                FROM leads
                WHERE LOWER(email) = ?
                ORDER BY id ASC
                LIMIT 1
            """, (email,)).fetchone()

            if lead is None:
                return None

            return dict(lead)
    def save_recommendations(self, lead_id, courses):
        if not courses:
            return {
                "success": False,
                "message": "No recommendations to save."
            }

        with sqlite3.connect(self.database_path) as conn:
            for course in courses:
                conn.execute("""
                    INSERT INTO recommendation_history
                    (lead_id, course_name)
                    VALUES (?, ?)
                """, (lead_id, course))

        return {
            "success": True,
            "message": "Recommendation history saved successfully!"
        } 
    def save_qualification(self, lead_id, qualification):
        with sqlite3.connect(self.database_path) as conn:
            conn.execute("""
                INSERT INTO lead_qualification
                (
                    lead_id,
                    lead_score,
                    lead_category,
                    recommended_action
                )
                VALUES (?, ?, ?, ?)
            """, (
                lead_id,
                qualification.get("lead_score"),
                qualification.get("lead_category"),
                qualification.get("recommended_action")
            ))
    
    def update_lead_status(self, lead_id, new_status, notes=""):

        allowed_statuses = [
            "New",
            "Contacted",
            "Follow-up",
            "Converted",
            "Lost"
        ]

        if new_status not in allowed_statuses:
            return {
                "success": False,
                "message": "Invalid lead status."
            }

        with sqlite3.connect(self.database_path) as conn:

            cursor = conn.execute(
                "SELECT status FROM leads WHERE id = ?",
                (lead_id,)
            )

            result = cursor.fetchone()

            if result is None:
                return {
                    "success": False,
                    "message": "Lead not found."
                }

            old_status = result[0]

            if old_status == new_status:
                return {
                    "success": True,
                    "message": "Lead already has this status."
                }

            conn.execute(
                "UPDATE leads SET status = ? WHERE id = ?",
                (new_status, lead_id)
            )

            conn.execute("""
                INSERT INTO lead_status_history
                (lead_id, old_status, new_status, notes)
                VALUES (?, ?, ?, ?)
            """, (
                lead_id,
                old_status,
                new_status,
                notes.strip()
            ))

        return {
            "success": True,
            "message": f"Lead status updated from {old_status} to {new_status}."
        }


        return {
                "success": True,
                "message": "Lead qualification saved successfully!"
            }

    def get_lead_status_history(self, lead_id):

        with sqlite3.connect(self.database_path) as conn:

            conn.row_factory = sqlite3.Row

            history = conn.execute("""
                SELECT
                    old_status,
                    new_status,
                    changed_at,
                    notes
                FROM lead_status_history
                WHERE lead_id = ?
                ORDER BY id DESC
            """, (lead_id,)).fetchall()

        return [dict(row) for row in history]
