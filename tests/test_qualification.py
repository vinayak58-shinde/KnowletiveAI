import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from agents.qualification_agent import LeadQualificationAgent


def main():

    agent = LeadQualificationAgent()

    students = [

        {
            "name": "Rahul Sharma",
            "email": "rahul@gmail.com",
            "phone": "9876543210",
            "education": "Graduate",
            "interest": "Artificial Intelligence",
            "budget": 25000,
            "learning_intent": "high"
        },

        {
            "name": "Priya Sharma",
            "email": "priya@gmail.com",
            "phone": "9876543211",
            "education": "Undergraduate",
            "interest": "Data Analytics",
            "budget": 15000,
            "learning_intent": "medium"
        },

        {
            "name": "Amit Kumar",
            "email": "invalid-email",
            "phone": "123",
            "education": "12th",
            "interest": "Product Management",
            "budget": 20000,
            "learning_intent": "low"
        }
    ]

    print("=" * 55)
    print("KNOWLETIVE AI - LEAD QUALIFICATION")
    print("=" * 55)

    for student in students:

        result = agent.qualify_lead(
            student,
            target_course_fee=20000
        )

        print("\nStudent:", result["student_name"])
        print("Score:", result["lead_score"], "/ 100")
        print("Category:", result["lead_category"])

        print("\nScoring reasons:")

        for reason in result["reasons"]:
            print("-", reason)

        print("\nRecommended action:")
        print(result["recommended_action"])

        print("-" * 55)


if __name__ == "__main__":
    main()
