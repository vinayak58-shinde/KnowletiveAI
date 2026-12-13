
from agents.lead_capture_agent import LeadCaptureAgent


class LeadQualificationAgent:

    def __init__(self):
        self.capture_agent = LeadCaptureAgent()

    def qualify_lead(self, student, target_course_fee=None):

        score = 0
        reasons = []

        # 1. Career interest: 25 points
        interest = student.get("interest", "").strip()

        if len(interest) >= 3:
            score += 25
            reasons.append("Clear career interest: +25")

        # 2. Education: 20 points
        education = student.get("education", "").lower()

        relevant_education = [
            "graduate",
            "undergraduate",
            "bachelor",
            "degree",
            "diploma",
            "postgraduate",
            "12th"
        ]

        if any(item in education for item in relevant_education):
            score += 20
            reasons.append("Relevant educational background: +20")

        # 3. Budget suitability: 20 points
        budget = student.get("budget")

        if budget is not None and target_course_fee is not None:

            try:
                budget = float(budget)
                target_course_fee = float(target_course_fee)

                if budget >= target_course_fee:
                    score += 20
                    reasons.append("Suitable course budget: +20")
                else:
                    reasons.append("Budget below course fee: +0")

            except (ValueError, TypeError):
                reasons.append("Budget information invalid: +0")

        else:
            reasons.append("Budget suitability unknown: +0")

        # 4. Learning intent: 20 points
        intent = student.get(
            "intent",
            student.get(
            "learning_intent",
            student.get("intent_level", "")
    )
            ).strip().lower()
        if intent == "high":
            score += 20
            reasons.append("High learning intent: +20")

        elif intent == "medium":
            score += 10
            reasons.append("Medium learning intent: +10")

        else:
            reasons.append("Low or unknown learning intent: +0")

        # 5. Contact validation: 15 points
        is_valid, validation_message = (
            self.capture_agent.validate_lead(student)
        )

        if is_valid:
            score += 15
            reasons.append("Valid contact information: +15")
        else:
            reasons.append(
                "Contact validation failed: " + validation_message
            )

        # Lead classification
        if score >= 75:
            category = "Hot"
            action = "Prioritise counsellor follow-up."

        elif score >= 45:
            category = "Warm"
            action = "Send personalised course information."

        else:
            category = "Cold"
            action = "Continue engagement and understand student needs."

        return {
            "student_name": student.get("name"),
            "lead_score": score,
            "lead_category": category,
            "reasons": reasons,
            "recommended_action": action
        }
