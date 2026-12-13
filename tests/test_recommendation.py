import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from agents.recommendation_agent import CourseRecommendationAgent


def main():

    agent = CourseRecommendationAgent()

    print("=" * 50)
    print("KNOWLETIVE AI - COURSE RECOMMENDATION TEST")
    print("=" * 50)

    interest = input("\nEnter student interest: ")

    budget = input("Enter student budget (INR): ")

    if budget.strip():
        budget = float(budget)
    else:
        budget = None

    results = agent.display_recommendations(
        interest,
        budget
    )

    print("\n" + results)


if __name__ == "__main__":
    main()
