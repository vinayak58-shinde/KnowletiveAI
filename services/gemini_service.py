

import os
import time
from dotenv import load_dotenv
from google import genai

load_dotenv()


class GeminiService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")

        if not api_key:
            raise ValueError("Gemini API key not found in .env")

        self.client = genai.Client(api_key=api_key)
        self.model = "gemini-3.5-flash-lite"

    def generate_response(self, prompt):
        for attempt in range(3):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=prompt
                )

                return response.text

            except Exception as error:
                error_message = str(error)

                if "503" in error_message and attempt < 2:
                    wait_time = 5 * (2 ** attempt)

                    print(
                        f"Gemini is busy. "
                        f"Retrying in {wait_time} seconds..."
                    )

                    time.sleep(wait_time)

                else:
                    print("Gemini API Error:", repr(error))
                    raise
