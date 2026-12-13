import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from agents.lead_capture_agent import LeadCaptureAgent


def main():

    agent = LeadCaptureAgent()

    student = {
        "name": "Rahul Sharma",
        "email": "rahul@gmail.com",
        "phone": "9876543210",
        "education": "Graduate",
        "interest": "Artificial Intelligence",
        "budget": 25000
    }

    print("=" * 50)
    print("KNOWLETIVE AI - LEAD CAPTURE TEST")
    print("=" * 50)

    result = agent.capture_lead(student)

    print("\nResult:")
    print(result)

    # Test invalid email
    invalid_student = student.copy()
    invalid_student["email"] = "invalid-email"

    print("\nTesting invalid email:")

    invalid_result = agent.capture_lead(invalid_student)

    print(invalid_result)


if __name__ == "__main__":
    main()
