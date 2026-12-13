

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from agents.manager_agent import ManagerAgent


manager = ManagerAgent()

student = {
    "name": "Rahul Sharma",
    "email": "rahul.demo@example.com",
    "phone": "9876543210",
    "education": "Graduate",
    "interest": "Artificial Intelligence",
    "budget": 25000,
    "intent_level": "high"
}

result = manager.run(
    student,
    "I am interested in learning Artificial Intelligence"
)

print("\n========== MANAGER AGENT RESULT ==========")

print("\n1. Engagement Response:")
print(result.get("engagement_response"))

print("\n2. Recommended Courses:")
print(result.get("recommended_courses"))

print("\n3. Recommendation Details:")
print(result.get("recommendation_text"))

print("\n4. Lead Capture:")
print(result.get("capture_result"))

print("\n5. Lead Qualification:")
print(result.get("qualification_result"))
