
from agents.engagement_agent import StudentEngagementAgent


def main():
    agent = StudentEngagementAgent()

    print("=" * 50)
    print("KNOWLETIVE AI - STUDENT ENGAGEMENT AGENT")
    print("=" * 50)

    while True:
        student_message = input("\nStudent: ")

        if student_message.lower() in ["exit", "quit"]:
            print("Thank you for visiting Knowletive!")
            break

        response = agent.respond(student_message)

        print("\nKnowletive AI:", response)


if __name__ == "__main__":
    main()
