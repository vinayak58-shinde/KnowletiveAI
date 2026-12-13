import sqlite3
from agents.manager_agent import ManagerAgent

student = {
    "name": "Qualification Save Test",
    "email": "qualification.save.test@example.com",
    "phone": "9876543210",
    "education": "B.Com Graduate",
    "interest": "Artificial Intelligence",
    "budget": 25000,
    "intent": "high"
}

manager = ManagerAgent()

result = manager.run(
    student,
    "I am interested in enrolling in an AI course."
)

print("Lead Result:")
print(result.get("capture_result"))

print("\nQualification Result:")
print(result.get("qualification_result"))

with sqlite3.connect("database/knowletive.db") as conn:
    record = conn.execute("""
        SELECT lead_id, lead_score, lead_category,
               recommended_action, qualified_at
        FROM lead_qualification
        WHERE lead_id = ?
        ORDER BY id DESC
        LIMIT 1
    """, (result["capture_result"]["lead_id"],)).fetchone()

print("\nSaved Qualification Record:")
print(record)