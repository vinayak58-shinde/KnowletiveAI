import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
from services.gemini_service import GeminiService

gemini = GeminiService()

question = """
A student has completed graduation in commerce.
They are interested in Artificial Intelligence but
have no coding experience. Explain how they can begin.
"""

answer = gemini.generate_response(question)

print("\nGemini AI Response:\n")
print(answer)
