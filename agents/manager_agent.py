
from typing import TypedDict, Any
from unittest import result

from langgraph.graph import StateGraph, START, END

from agents.engagement_agent import StudentEngagementAgent
from agents.recommendation_agent import CourseRecommendationAgent
from agents.lead_capture_agent import LeadCaptureAgent
from agents.qualification_agent import LeadQualificationAgent


class ManagerState(TypedDict, total=False):
    student: dict
    message: str
    engagement_response: str
    recommendation_text: str
    recommended_courses: list
    capture_result: dict
    qualification_result: dict
    target_course_fee: float


class ManagerAgent:
    def __init__(self):
        self.engagement_agent = StudentEngagementAgent()
        self.recommendation_agent = CourseRecommendationAgent()
        self.lead_capture_agent = LeadCaptureAgent()
        self.qualification_agent = LeadQualificationAgent()

        graph = StateGraph(ManagerState)

        graph.add_node("engagement", self.engagement_node)
        graph.add_node("recommendation", self.recommendation_node)
        graph.add_node("lead_capture", self.lead_capture_node)
        graph.add_node("qualification", self.qualification_node)

        graph.add_edge(START, "engagement")
        graph.add_edge("engagement", "recommendation")
        graph.add_edge("recommendation", "lead_capture")

        graph.add_conditional_edges(
            "lead_capture",
            self.route_after_capture,
            {
                "qualify": "qualification",
                "stop": END
            }
        )

        graph.add_edge("qualification", END)

        self.workflow = graph.compile()

    def engagement_node(self, state: ManagerState):
        response = self.engagement_agent.respond(
            state.get("message", "Hello")
        )
        return {"engagement_response": response}

    def recommendation_node(self, state):
        student = state.get("student", {})

        interest = student.get("interest", "")
        budget = student.get("budget")
        education = student.get("education", "")

        if budget is not None and budget != "":
            budget = float(budget)
        else:
            budget = None

        results = self.recommendation_agent.recommend(
            interest,
            budget,
            education
        )

        recommendation_text = (
            self.recommendation_agent.display_recommendations(
                interest,
                budget,
                education
            )
        )

        course_names = [
            item["course"]["name"]
            for item in results
        ]

        target_course_fee = (
            results[0]["course"].get("fee")
            if results else None
        )

        return {
            "recommendation_text": recommendation_text,
            "recommended_courses": course_names,
            "target_course_fee": target_course_fee
        }

    def lead_capture_node(self, state):
        result = self.lead_capture_agent.capture_lead(
            state.get("student", {})
        )

        if result.get("success"):
            lead_id = result.get("lead_id")
            courses = state.get("recommended_courses", [])

            if lead_id and courses:
                self.lead_capture_agent.save_recommendations(
                    lead_id,
                    courses
                )

        return {"capture_result": result}

    def route_after_capture(self, state: ManagerState):
        result = state.get("capture_result", {})

        if result.get("success"):
            return "qualify"

        return "stop"

    def qualification_node(self, state):
        result = self.qualification_agent.qualify_lead(
            state.get("student", {}),
            state.get("target_course_fee")
        )

        capture_result = state.get("capture_result", {})
        lead_id = capture_result.get("lead_id")

        if lead_id:
            self.lead_capture_agent.save_qualification(
                lead_id,
                result
            )

        return {"qualification_result": result}

    def run(self, student: dict, message: str = "Hello"):
        return self.workflow.invoke({
            "student": student,
            "message": message
        })
