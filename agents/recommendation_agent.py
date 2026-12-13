
import json
import re
from pathlib import Path


class CourseRecommendationAgent:

    def __init__(self):
        project_root = Path(__file__).resolve().parent.parent
        courses_file = project_root / "knowledge_base" / "courses.json"

        with open(courses_file, "r", encoding="utf-8") as file:
            self.data = json.load(file)

        self.courses = self.data["courses"]

        # Explicitly related career interests.
        self.related_interests = {
            "ai": ["artificial intelligence"],
            "artificial intelligence": ["ai"],
            "data analytics": ["data analysis"],
            "data analysis": ["data analytics"],
            "product management": ["product manager"],
            "digital marketing": ["marketing"],
            "marketing": ["digital marketing"],
            "web development": ["full stack development"],
        }

    def normalize(self, text):
        return " ".join(re.findall(r"[a-z0-9]+", text.lower()))

    def recommend(self, interest, budget=None, education=None):

        interest = self.normalize(interest)

        if not interest:
            return []

        related_terms = self.related_interests.get(interest, [])

        recommendations = []

        for course in self.courses:

            score = 0
            reasons = []

            course_name = self.normalize(course.get("name", ""))
            domain = self.normalize(course.get("domain", ""))
            modules = [
                self.normalize(module)
                for module in course.get("modules", [])
            ]

            # 1. Exact course name or domain match.
            if interest == course_name or interest == domain:
                score += 10
                reasons.append("Strong match with your career interest.")

            # 2. Explicitly related career interests.
            elif interest in related_terms:
                score += 5
                reasons.append("Related to your stated career interest.")

            # 3. Match a complete interest phrase in a module.
            matching_modules = [
                module for module in modules
                if interest == module
            ]

            if matching_modules:
                score += 2
                reasons.append(
                    "Includes a module relevant to your interest."
                )

            # 4. Budget suitability.
            fee = course.get("fee", 0)

            if budget is not None:
                if fee <= budget:
                    score += 5
                    reasons.append("Within your stated budget.")
                else:
                    score -= 5
                    reasons.append("Above your stated budget.")

            # 5. Education eligibility information.
            if education:
                eligibility = self.normalize(
                    course.get("eligibility", "")
                )

                if "any graduate" in eligibility:
                    education_words = self.normalize(education).split()

                    if any(
                        word in education_words
                        for word in ["graduate", "bachelor", "degree", "bcom", "bba", "bca"]
                    ):
                        score += 1
                        reasons.append(
                            "Your educational background appears compatible "
                            "with the listed eligibility."
                        )

            # Keep only courses with actual interest relevance.
            interest_match = (
                interest == course_name
                or interest == domain
                or interest in related_terms
                or bool(matching_modules)
            )

            if interest_match:
                recommendations.append({
                    "course": course,
                    "score": score,
                    "within_budget": budget is None or fee <= budget,
                    "reasons": reasons
                })

        # Affordable courses first, then higher relevance.
        recommendations.sort(
            key=lambda item: (
                item["within_budget"],
                item["score"]
            ),
            reverse=True
        )

        return recommendations[:3]

    def display_recommendations(self, interest, budget=None, education=None):

        results = self.recommend(interest, budget, education)

        if not results:
            return (
                "I couldn't find a directly matching course. "
                "Please try another career interest."
            )

        affordable = [
            item for item in results
            if item["within_budget"]
        ]

        alternatives = [
            item for item in results
            if not item["within_budget"]
        ]

        response = ""

        if affordable:
            response += "Recommended courses within your budget:\n"

            for index, item in enumerate(affordable, start=1):
                course = item["course"]

                response += (
                    f"\n{index}. {course['name']}"
                    f"\nDuration: {course['duration']}"
                    f"\nIllustrative Fee: Rs. {course['fee']}"
                    f"\nLevel: {course['level']}"
                    f"\nWhy it matches:"
                )

                for reason in item["reasons"]:
                    response += f"\n- {reason}"

                response += "\n"

        if alternatives:
            response += "\nOther relevant courses above your budget:\n"

            for item in alternatives:
                course = item["course"]

                response += (
                    f"\n- {course['name']}"
                    f" | Fee: Rs. {course['fee']}"
                    f" | Duration: {course['duration']}"
                )

        if not affordable and alternatives:
            response += (
                "\nNo directly matching course is currently within "
                "your stated budget."
            )

        response += (
            "\n\nNote: These are fictional demonstration courses "
            "and prices, not verified Knowletive offerings."
        )

        return response
