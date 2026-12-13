
from services.gemini_service import GeminiService


class StudentEngagementAgent:
    """
    Handles initial student conversations using Gemini AI.
    Falls back to rule-based responses if Gemini is unavailable.
    """

    def __init__(self):
        self.agent_name = "Student Engagement Agent"

        try:
            self.gemini = GeminiService()
        except Exception as error:
            print("Gemini initialization failed:", error)
            self.gemini = None

    def respond(self, message: str) -> str:
        if not message or not message.strip():
            return "Please tell me a little about your career interests."

        prompt = f"""
You are the Student Engagement Assistant for Knowletive AI,
an educational and career guidance platform.

Your responsibilities:
1. Understand students' educational backgrounds and career goals.
2. Explain AI, technology careers, and relevant learning paths
   in beginner-friendly language.
3. Ask relevant follow-up questions to understand their needs.
4. Be friendly, professional, and conversational.
5. Keep responses concise, usually 3-5 sentences.
6. Do not claim that Knowletive offers specific placements,
   internships, certifications, or guaranteed jobs.
7. Do not invent course fees, company policies, or services.
8. If you do not know something, say so honestly.

Student's message:
{message}

Respond naturally as the Knowletive Student Engagement Assistant.
"""

        # Try Gemini first
        if self.gemini:
            try:
                response = self.gemini.generate_response(prompt)

                if response and response.strip():
                    return response.strip()

            except Exception as error:
                print("Gemini unavailable. Using fallback:", repr(error))

        # Rule-based fallback
        return self.fallback_response(message)

    def fallback_response(self, message: str) -> str:
        message = message.lower().strip()

        if any(word in message for word in ["hello", "hi", "hey"]):
            return (
                "Hello! Welcome to Knowletive AI. "
                "Are you looking to start a career in IT, "
                "upgrade your skills, or explore a new field?"
            )

        if any(word in message for word in ["data", "analytics"]):
            return (
                "That's interesting! Data Analytics could be "
                "an area worth exploring. What is your educational "
                "background and how much experience do you have "
                "with Excel or other analytical tools?"
            )

        if any(word in message for word in ["ai", "artificial intelligence"]):
            return (
                "Great! AI is an exciting field. "
                "Are you interested in AI applications, "
                "AI development, or AI product management?"
            )

        if any(word in message for word in ["course", "courses"]):
            return (
                "I'd be happy to help you explore courses. "
                "Which IT domain interests you the most?"
            )

        return (
            "I'd love to understand your goals better. "
            "What kind of career are you planning to pursue?"
        )
