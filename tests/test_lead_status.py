
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.lead_capture_agent import LeadCaptureAgent

agent = LeadCaptureAgent()

# Find an existing student record
with __import__("sqlite3").connect(agent.database_path) as conn:
    result = conn.execute(
        "SELECT id, status FROM leads ORDER BY id DESC LIMIT 1"
    ).fetchone()

if result is None:
    print("No student records found. Add a student first.")
else:
    lead_id, old_status = result

    print("\n========== LEAD STATUS TEST ==========")
    print("Student ID:", lead_id)
    print("Previous Status:", old_status)

    # Test status update
    update_result = agent.update_lead_status(
        lead_id,
        "Contacted",
        "Counsellor contacted the student."
    )

    print("\n1. Status Update:")
    print(update_result)

    # Test invalid status
    invalid_result = agent.update_lead_status(
        lead_id,
        "Invalid Status"
    )

    print("\n2. Invalid Status Test:")
    print(invalid_result)

    # Test nonexistent student
    missing_result = agent.update_lead_status(
        999999,
        "Contacted"
    )

    print("\n3. Missing Student Test:")
    print(missing_result)

    # Verify history
    with __import__("sqlite3").connect(agent.database_path) as conn:
        history = conn.execute("""
            SELECT old_status, new_status, notes
            FROM lead_status_history
            WHERE lead_id = ?
            ORDER BY id DESC
            LIMIT 1
        """, (lead_id,)).fetchone()

    print("\n4. Status History:")
    print(history)

    print("\n========== TEST COMPLETED ==========")
