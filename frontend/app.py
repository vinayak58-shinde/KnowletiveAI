

import sys
import json
import re
from pathlib import Path
import sqlite3

import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.manager_agent import ManagerAgent
from agents.lead_capture_agent import LeadCaptureAgent


st.set_page_config(
    page_title="Knowletive | Student Learning Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"

)
# Initialize Streamlit session state
if "student" not in st.session_state:
    st.session_state.student = {}

if "workflow_result" not in st.session_state:
    st.session_state.workflow_result = None
if "selected_course_id" not in st.session_state:
    st.session_state.selected_course_id = None



# ==========================================
# PREMIUM SIDEBAR NAVIGATION
# ==========================================

with st.sidebar:

    st.markdown("""
        <div style="padding: 12px 0 20px 0;">
            <h2 style="margin:0; color:#5145CD;">
                🎓 KNOWLETIVE
            </h2>
            <p style="color:#888; font-size:12px; margin-top:4px;">
                AI-powered learning platform
            </p>
        </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown(
        "<p style='font-size:11px; color:#888; font-weight:600;'>MAIN MENU</p>",
        unsafe_allow_html=True
    )

    navigation_options = [
        "📊  Dashboard",
        "📚  Explore Courses",
        "🤖  AI Student Assistant",
        "🧭  Career Guidance",
        "👨‍🎓  Student Database",
        "🎯  Lead Management"
    ]

    selected_page = st.radio(
        "Navigation",
        navigation_options,
        key="Navigation",
        label_visibility="collapsed"
    )

    page = selected_page.split("  ", 1)[1]

    st.divider()

    st.markdown(
        "<p style='font-size:11px; color:#888; font-weight:600;'>SYSTEM STATUS</p>",
        unsafe_allow_html=True
    )

    st.success("Development Mode")
    st.caption("🟢 Gemini AI integration")
    st.caption("📁 Fictional demonstration data")

    st.markdown("""
        <div style="
            margin-top:30px;
            padding:12px;
            background:#F5F3FF;
            border-radius:10px;
            text-align:center;
        ">
            <p style="color:#5145CD; font-size:12px; margin:0;">
                KNOWLETIVE AI
            </p>
            <p style="color:#777; font-size:10px; margin:4px 0 0 0;">
                Student Learning Platform
            </p>
        </div>
    """, unsafe_allow_html=True)


    # Dashboard header

# Load course catalogue
courses_path = PROJECT_ROOT / "knowledge_base" / "courses.json"

with open(courses_path, "r", encoding="utf-8") as file:
    course_data = json.load(file)

courses = course_data["courses"]
database_path = (
    PROJECT_ROOT / "database" / "knowletive.db"
)




# ==========================================
# PAGE 1: PREMIUM DASHBOARD
# ==========================================

if page == "Dashboard":

    # Dashboard-specific styling
    st.markdown("""
    <style>
    .welcome-banner {
        background: linear-gradient(120deg, #5145CD, #7868E8);
        padding: 32px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
        box-shadow: 0 8px 24px rgba(81, 69, 205, 0.16);
    }

    .welcome-banner h1 {
        color: white !important;
        font-size: 32px;
        margin-bottom: 8px;
    }

    .welcome-banner p {
        color: #F0EEFF;
        font-size: 15px;
        margin-bottom: 0;
    }

    .section-heading {
        color: #302D55;
        font-size: 21px;
        font-weight: 750;
        margin-top: 22px;
        margin-bottom: 14px;
    }

    .course-tag {
        display: inline-block;
        background: #F0EEFF;
        color: #5145CD;
        padding: 5px 10px;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }

    .activity-item {
        background: white;
        border: 1px solid #EAE8F5;
        border-radius: 12px;
        padding: 15px;
        margin-bottom: 10px;
    }

    .activity-item strong {
        color: #302D55;
    }

    .muted-text {
        color: #85839A;
        font-size: 13px;
    }
    </style>
    """, unsafe_allow_html=True)

    # Load current session information
    student = st.session_state.student
    result = st.session_state.workflow_result

    # Fetch platform information from database
    with sqlite3.connect(database_path) as conn:

        total_students = conn.execute(
            "SELECT COUNT(*) FROM leads"
        ).fetchone()[0]

        total_recommendations = conn.execute(
            "SELECT COUNT(*) FROM recommendation_history"
        ).fetchone()[0]

        latest_student = conn.execute("""
            SELECT name, education, interest
            FROM leads
            ORDER BY id DESC
            LIMIT 1
        """).fetchone()

        records = conn.execute("""
            SELECT
                leads.name,
                recommendation_history.course_name,
                recommendation_history.recommended_at
            FROM recommendation_history
            JOIN leads
            ON recommendation_history.lead_id = leads.id
            ORDER BY recommendation_history.id DESC
            LIMIT 5
        """).fetchall()

    # Welcome banner
    st.markdown("""
    <div class="welcome-banner">
        <h1>Welcome to Knowletive 👋</h1>
        <p>Your learning journey starts here.
        Discover courses, explore career opportunities
        and get personalised AI-powered guidance.</p>
    </div>
    """, unsafe_allow_html=True)

    # Platform statistics
    st.markdown(
        '<div class="section-heading">Platform Overview</div>',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "👨‍🎓 Registered Students",
        total_students
    )

    col2.metric(
        "📚 Course Recommendations",
        total_recommendations
    )

    col3.metric(
        "🎓 Available Courses",
        len(courses)
    )

    # Student profile
    st.markdown(
        '<div class="section-heading">Your Student Profile</div>',
        unsafe_allow_html=True
    )

    # Prefer the current session student; otherwise show
    # the latest saved student from the database.
    if student:
        profile = student
    elif latest_student:
        profile = {
            "name": latest_student[0],
            "education": latest_student[1],
            "interest": latest_student[2]
        }
    else:
        profile = None

    if profile:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Student Name",
            profile.get("name", "Not available")
        )

        col2.metric(
            "Education",
            profile.get("education", "Not available")
        )

        col3.metric(
            "Career Interest",
            profile.get("interest", "Not available")
        )

    else:
        st.info(
            "Your student profile will appear here after "
            "you complete the AI Student Assistant conversation."
        )

    # Recommendations
    st.markdown(
        '<div class="section-heading">Your Learning Recommendations</div>',
        unsafe_allow_html=True
    )

    if result:

        recommended_courses = result.get(
            "recommended_courses", []
        )

        if recommended_courses:

            course_columns = st.columns(
                min(len(recommended_courses), 3)
            )

            for index, course in enumerate(recommended_courses):

                with course_columns[index % len(course_columns)]:

                    with st.container(border=True):
                        st.markdown("📘 **Recommended for you**")
                        st.subheader(course)

        else:
            st.info("No matching courses were found.")

        with st.expander("View recommendation explanation"):
            st.write(
                result.get(
                    "recommendation_text",
                    "No recommendation explanation available."
                )
            )

    else:
        st.info(
            "Complete your AI Student Assistant conversation "
            "to receive personalised course recommendations."
        )

    # Lead qualification
    st.markdown(
        '<div class="section-heading">Lead Assessment</div>',
        unsafe_allow_html=True
    )

    if result:

        qualification = result.get("qualification_result")

        if qualification:

            col1, col2 = st.columns(2)

            col1.metric(
                "Lead Score",
                f"{qualification.get('lead_score', 0)}/100"
            )

            col2.metric(
                "Lead Category",
                qualification.get("lead_category", "Not available")
            )

            with st.expander("View qualification details"):
                for reason in qualification.get("reasons", []):
                    st.write(f"• {reason}")

        else:
            st.info("Lead qualification has not been completed.")

    else:
        st.info(
            "Your lead assessment will appear after "
            "completing the AI Student Assistant conversation."
        )

    # Recent activity
    st.markdown(
        '<div class="section-heading">Recent Platform Activity</div>',
        unsafe_allow_html=True
    )

    if records:

        for name, course, timestamp in records:

            st.markdown(
                f"""
                <div class="activity-item">
                    <strong>📘 {course}</strong><br>
                    <span class="muted-text">
                        Recommended for {name}
                    </span><br>
                    <span class="muted-text">
                        {timestamp}
                    </span>
                </div>
                """,
                unsafe_allow_html=True
            )

    else:
        st.info("No recommendation activity available yet.")
# ==========================================
# PAGE 2: EXPLORE COURSES
# ==========================================

if page == "Explore Courses":

    st.title("Explore Courses")

    st.caption(
        "Discover learning programmes designed to build your skills and career."
    )

    st.info(
        "Demonstration only. All course information and fees "
        "are fictional and not verified Knowletive offerings."
    )
    # Course search and filters
    st.markdown("### Find Your Course")

    search_col, filter_col = st.columns([2, 1])

    with search_col:
        search_query = st.text_input(
            "Search courses",
            placeholder="Search by course name, skill or domain..."
        )

    with filter_col:
        domains = sorted(set(course["domain"] for course in courses))

        selected_domain = st.selectbox(
            "Filter by domain",
            ["All Domains"] + domains
        )

    filtered_courses = []

    for course in courses:

        searchable_text = (
            course.get("name", "") + " " +
            course.get("domain", "") + " " +
            " ".join(course.get("modules", []))
        ).lower()

        matches_search = search_query.lower() in searchable_text

        matches_domain = (
            selected_domain == "All Domains"
            or course["domain"] == selected_domain
        )

        if matches_search and matches_domain:
            filtered_courses.append(course)        
    # Featured courses
    st.markdown(
        '<div class="section-heading">Explore Featured Courses</div>',
        unsafe_allow_html=True
    )
    if not filtered_courses:
        st.warning("No courses found. Try another search.")

    course_columns = st.columns(3)
    for index, course in enumerate(filtered_courses):
        with course_columns[index % 3]:
            with st.container(border=True):

                st.markdown(
                    f'<span class="course-tag">{course["domain"]}</span>',
                    unsafe_allow_html=True
                )

                st.subheader(course["name"])

                st.caption(f"Level: {course['level']}")

                st.write(f"⏱️ {course['duration']}")
                st.write(f"💰 ₹{course['fee']:,}")
                if st.button(
                    "Explore Programme",
                    key=f"explore_{course['id']}",
                    use_container_width=True
                ):
                    st.session_state.selected_course_id = course["id"]
                    st.rerun()
                
        # Selected course details
    selected_course = next(
        (
            course for course in courses
            if course["id"] == st.session_state.selected_course_id
        ),
        None
    )

    if selected_course:

        st.divider()
        st.markdown("## Programme Details")

        st.subheader(selected_course["name"])

        st.write("**Domain:**", selected_course.get("domain", "N/A"))
        st.write("**Duration:**", selected_course.get("duration", "N/A"))
        st.write("**Fees:**", f"₹{selected_course.get('fee', 0):,}")

        st.markdown("### Course Modules")

        for module in selected_course.get("modules", []):
            st.write(f"• {module}")

        st.markdown("### Eligibility")
        st.write(selected_course.get("eligibility", "Details not available."))

        st.markdown("### Internship & Placement")
        st.write(selected_course.get("internship", "Details not available."))
        st.write(selected_course.get("placement_assistance", "Details not available."))
    st.caption(
        "Demonstration only. All course information and fees "
        "are fictional and not verified Knowletive offerings."
    )


    


# PAGE 4: CAREER GUIDANCE

# ==========================================
# PAGE 4: PREMIUM CAREER GUIDANCE
# ==========================================

if page == "Career Guidance":

    st.markdown("""
    <style>
    .career-hero {
        background: linear-gradient(120deg, #30277D, #6557D9, #8879EF);
        padding: 30px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
    }

    .career-hero h1 {
        color: white !important;
        margin-bottom: 8px;
    }

    .career-hero p {
        color: #F0EEFF;
        margin: 0;
    }

    .career-skill {
        display: inline-block;
        background: #F0EEFF;
        color: #5145CD;
        padding: 6px 10px;
        margin: 4px 3px 4px 0;
        border-radius: 20px;
        font-size: 12px;
        font-weight: 600;
    }

    .career-description {
        color: #68657D;
        line-height: 1.6;
    }
    </style>
    """, unsafe_allow_html=True)

    # Career page header
    st.markdown("""
    <div class="career-hero">
        <h1>🎯 Discover Your Career Path</h1>
        <p>
            Explore emerging career opportunities, identify
            essential skills and take the first step towards
            your professional goals.
        </p>
    </div>
    """, unsafe_allow_html=True)

    career_paths = [
        {
            "name": "Artificial Intelligence",
            "icon": "🤖",
            "category": "Technology",
            "skills": [
                "AI Fundamentals",
                "Generative AI",
                "Prompt Engineering"
            ],
            "description": (
                "Explore how artificial intelligence is applied "
                "to solve business problems and improve products."
            ),
            "roles": "AI Product Associate, AI Business Analyst, AI Solutions Associate"
        },
        {
            "name": "Data Analytics",
            "icon": "📊",
            "category": "Data & Insights",
            "skills": [
                "Excel",
                "SQL",
                "Power BI",
                "Data Visualization"
            ],
            "description": (
                "Learn to interpret data, identify patterns and "
                "support better business decisions."
            ),
            "roles": "Data Analyst, Business Analyst, Product Analyst"
        },
        {
            "name": "Product Management",
            "icon": "🚀",
            "category": "Business & Technology",
            "skills": [
                "Product Strategy",
                "Market Research",
                "User Stories",
                "Product Analytics"
            ],
            "description": (
                "Understand customer problems, define product "
                "solutions and coordinate product development."
            ),
            "roles": "APM, Product Associate, Product Operations Associate"
        },
        {
            "name": "Digital Marketing",
            "icon": "📱",
            "category": "Marketing",
            "skills": [
                "SEO",
                "Social Media",
                "Google Ads",
                "Content Strategy"
            ],
            "description": (
                "Explore digital channels, customer acquisition "
                "and online brand growth."
            ),
            "roles": "Digital Marketing Associate, SEO Analyst, Growth Associate"
        }
    ]

    st.markdown("## Explore Career Pathways")

    st.caption(
        "Explore different domains and understand the skills "
        "and entry-level roles associated with each."
    )

    # Career cards
    career_columns = st.columns(2)

    for index, career in enumerate(career_paths):

        with career_columns[index % 2]:

            with st.container(border=True):

                st.markdown(
                    f"### {career['icon']} {career['name']}"
                )

                st.caption(career["category"])

                st.write(career["description"])

                st.markdown("**Skills to develop**")

                skill_html = "".join(
                    f'<span class="career-skill">{skill}</span>'
                    for skill in career["skills"]
                )

                st.markdown(
                    skill_html,
                    unsafe_allow_html=True
                )

                st.divider()

                st.markdown("**Possible entry-level roles**")

                st.write(career["roles"])

    st.divider()

    st.markdown("## Build Your Career Foundation")

    step1, step2, step3 = st.columns(3)

    with step1:
        with st.container(border=True):
            st.markdown("### 01 · Learn")
            st.write(
                "Build foundational knowledge in your "
                "chosen domain."
            )

    with step2:
        with st.container(border=True):
            st.markdown("### 02 · Practise")
            st.write(
                "Apply your knowledge through projects "
                "and practical exercises."
            )

    with step3:
        with st.container(border=True):
            st.markdown("### 03 · Prepare")
            st.write(
                "Build a portfolio, prepare for interviews "
                "and explore relevant opportunities."
            )

    st.info(
        "These are illustrative career pathways and possible roles. "
        "They are not employment or placement guarantees."
    )


# ==========================================
# PAGE 5: PREMIUM STUDENT DATABASE
# ==========================================

if page == "Student Database":

    st.markdown("""
    <style>
    .database-hero {
        background: linear-gradient(120deg, #30277D, #6557D9, #8879EF);
        padding: 30px;
        border-radius: 18px;
        color: white;
        margin-bottom: 24px;
    }

    .database-hero h1 {
        color: white !important;
        margin-bottom: 8px;
    }

    .database-hero p {
        color: #F0EEFF;
        margin: 0;
    }

    .database-section {
        color: #5145CD;
        font-weight: 750;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="database-hero">
        <h1>👥 Student Database</h1>
        <p>
            Manage registered students, review their profiles,
            track qualification scores and monitor course
            recommendation activity.
        </p>
    </div>
    """, unsafe_allow_html=True)

    database_path = (
        Path(__file__).resolve().parent.parent
        / "database"
        / "knowletive.db"
    )

    with sqlite3.connect(database_path) as conn:

        conn.row_factory = sqlite3.Row

        students = conn.execute("""
            SELECT
                leads.id,
                leads.name,
                leads.email,
                leads.phone,
                leads.education,
                leads.interest,
                leads.budget,
                leads.status,
                (
                    SELECT lead_score
                    FROM lead_qualification
                    WHERE lead_qualification.lead_id = leads.id
                    ORDER BY id DESC
                    LIMIT 1
                ) AS lead_score,
                (
                    SELECT lead_category
                    FROM lead_qualification
                    WHERE lead_qualification.lead_id = leads.id
                    ORDER BY id DESC
                    LIMIT 1
                ) AS lead_category
            FROM leads
            ORDER BY leads.id DESC
        """).fetchall()

    students = [dict(student) for student in students]

    # Database overview
    total_students = len(students)

    contacted_students = sum(
        1 for student in students
        if student["status"] == "Contacted"
    )

    converted_students = sum(
        1 for student in students
        if student["status"] == "Converted"
    )

    hot_leads = sum(
        1 for student in students
        if student["lead_category"] == "Hot"
    )

    st.markdown("## Database Overview")

    metric1, metric2, metric3, metric4 = st.columns(4)

    metric1.metric("Total Students", total_students)
    metric2.metric("Contacted", contacted_students)
    metric3.metric("Converted", converted_students)
    metric4.metric("Hot Leads", hot_leads)

    st.divider()

    # Student records
    st.markdown("## Student Records")

    if students:

        search = st.text_input(
            "Search students",
            placeholder="Search by name, email or interest..."
        )

        status_filter = st.selectbox(
            "Filter by lead status",
            [
                "All Statuses",
                "New",
                "Contacted",
                "Follow-up",
                "Converted",
                "Lost"
            ]
        )

        filtered_students = [
            student for student in students
            if (
                search.lower() in (student["name"] or "").lower()
                or search.lower() in (student["email"] or "").lower()
                or search.lower() in (student["interest"] or "").lower()
            )
            and (
                status_filter == "All Statuses"
                or student["status"] == status_filter
            )
        ]

        display_students = [
            {
                "ID": student["id"],
                "Name": student["name"],
                "Email": student["email"],
                "Interest": student["interest"],
                "Status": student["status"],
                "Score": student["lead_score"],
                "Category": student["lead_category"]
            }
            for student in filtered_students
        ]

        st.dataframe(
            display_students,
            use_container_width=True,
            hide_index=True
        )

        st.caption(
            f"Showing {len(filtered_students)} of "
            f"{total_students} registered students."
        )

        st.divider()

        # Student profile
        st.markdown("## Student Profile")

        if filtered_students:

            selected_student = st.selectbox(
                "Select a student",
                filtered_students,
                format_func=lambda student: (
                    f'{student["name"]} | '
                    f'{student["email"]} | '
                    f'ID: {student["id"]}'
                )
            )

            with st.container(border=True):

                st.markdown(
                    f"### 👤 {selected_student['name']}"
                )

                st.caption(
                    f"Student ID: {selected_student['id']}"
                )

                col1, col2 = st.columns(2)

                with col1:
                    st.markdown("**Contact Information**")
                    st.write(
                        "Email:",
                        selected_student["email"] or "Not provided"
                    )
                    st.write(
                        "Phone:",
                        selected_student["phone"] or "Not provided"
                    )
                    st.write(
                        "Education:",
                        selected_student["education"] or "Not provided"
                    )

                with col2:
                    st.markdown("**Learning Information**")
                    st.write(
                        "Interest:",
                        selected_student["interest"] or "Not provided"
                    )

                    budget = selected_student["budget"]

                    st.write(
                        "Budget:",
                        f"₹{budget:,.0f}" if budget is not None
                        else "Not specified"
                    )

                    st.write(
                        "Lead Status:",
                        selected_student["status"]
                    )

            # Qualification information
            st.markdown("### 📊 Lead Qualification")

            with sqlite3.connect(database_path) as conn:

                qualification = conn.execute("""
                    SELECT
                        lead_score,
                        lead_category,
                        recommended_action,
                        qualified_at
                    FROM lead_qualification
                    WHERE lead_id = ?
                    ORDER BY id DESC
                    LIMIT 1
                """, (selected_student["id"],)).fetchone()

            if qualification:

                score, category, action, qualified_at = qualification

                col1, col2 = st.columns(2)

                col1.metric("Lead Score", f"{score}/100")
                col2.metric("Lead Category", category)

                st.write("**Recommended Follow-up**")
                st.info(action or "No follow-up action recorded.")

                st.caption(
                    f"Last qualified: {qualified_at}"
                )

            else:
                st.info(
                    "This student has not been qualified yet."
                )

            # Recommendation history
            st.markdown("### 📚 Course Recommendation History")

            with sqlite3.connect(database_path) as conn:

                history = conn.execute("""
                    SELECT course_name, recommended_at
                    FROM recommendation_history
                    WHERE lead_id = ?
                    ORDER BY id DESC
                """, (selected_student["id"],)).fetchall()

            if history:

                for course, timestamp in history:

                    with st.container(border=True):

                        st.markdown(f"**📘 {course}**")
                        st.caption(
                            f"Recommended at: {timestamp}"
                        )

            else:

                st.info(
                    "No course recommendations found for this student."
                )

        else:

            st.info(
                "No students match your search or selected status."
            )

    else:

        st.info(
            "No students registered yet. Student records will "
            "appear here after registration."
        )


st.markdown("""
<style>

/* Main application */
.stApp {
    background-color: #F8F9FE;
}

/* Main content spacing */
.block-container {
    padding-top: 2.5rem;
    padding-bottom: 3rem;
    max-width: 1400px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background-color: #FFFFFF;
    border-right: 1px solid #E8EAF2;
}

[data-testid="stSidebar"] h2 {
    color: #5145CD;
    font-weight: 800;
    letter-spacing: 1px;
}

/* Headings */
h1 {
    color: #252347;
    font-weight: 800;
    letter-spacing: -1px;
}

h2, h3 {
    color: #302D55;
    font-weight: 700;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: #FFFFFF;
    border: 1px solid #E9E7F5;
    border-radius: 14px;
    padding: 20px;
    box-shadow: 0 3px 12px rgba(45, 35, 100, 0.04);
}

[data-testid="stMetricLabel"] {
    color: #77758F;
    font-weight: 600;
}

[data-testid="stMetricValue"] {
    color: #5145CD;
    font-weight: 800;
}

/* Containers and cards */
[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border-radius: 14px;
    border-color: #E8E7F3;
}

/* Buttons */
.stButton > button {
    background-color: #5145CD;
    color: #FFFFFF;
    border: none;
    border-radius: 9px;
    padding: 0.55rem 1.2rem;
    font-weight: 600;
    transition: all 0.2s ease;
}

.stButton > button:hover {
    background-color: #4035B5;
    color: #FFFFFF;
    border: none;
    box-shadow: 0 4px 12px rgba(81, 69, 205, 0.2);
}

/* Input fields */
.stTextInput input,
.stTextArea textarea,
.stNumberInput input {
    border-radius: 9px;
    border: 1px solid #DEDFEA;
    background-color: #FFFFFF;
}

/* Select boxes */
[data-testid="stSelectbox"] {
    border-radius: 9px;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    border-radius: 12px;
    border: 1px solid #ECEAF5;
    padding: 12px;
}

/* Dividers */
hr {
    border-color: #E9E7F2;
}

/* Captions */
.stCaption {
    color: #85839A;
}

/* Data tables */
[data-testid="stDataFrame"] {
    border: 1px solid #E8E7F3;
    border-radius: 10px;
    overflow: hidden;
}

</style>
""", unsafe_allow_html=True)


# Initialise conversation state
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! Welcome to Knowletive. May I know your full name?"
        }
    ]

if "student" not in st.session_state:
    st.session_state.student = {}

if "step" not in st.session_state:
    st.session_state.step = "name"

if "workflow_result" not in st.session_state:
    st.session_state.workflow_result = None


# Process each student response
def process_response(answer):
    step = st.session_state.step
    student = st.session_state.student

    if step == "name":
        if len(answer.strip()) < 2:
            reply = "Please enter a valid name."
        else:
            student["name"] = answer.strip()
            st.session_state.step = "email"
            reply = "Thank you! What is your email address?"

    elif step == "email":
        if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", answer.strip()):
            reply = "That email doesn't look valid. Please enter a valid email address."
        else:
            student["email"] = answer.strip()
            st.session_state.step = "phone"
            reply = "Great! What is your phone number, including country code if applicable?"

    elif step == "phone":
        if not re.fullmatch(r"\+?[0-9]{10,15}", answer.strip()):
            reply = "Please enter a valid phone number containing 10–15 digits."
        else:
            student["phone"] = answer.strip()
            st.session_state.step = "education"
            reply = "What is your highest education qualification?"

    elif step == "education":
        if not answer.strip():
            reply = "Please tell me your education qualification."
        else:
            student["education"] = answer.strip()
            st.session_state.step = "interest"
            reply = "Which career field are you interested in? For example, AI, Data Analytics or Product Management."

    elif step == "interest":
        if not answer.strip():
            reply = "Please tell me which career field interests you."
        else:
            student["interest"] = answer.strip()
            st.session_state.step = "budget"
            reply = "What is your approximate learning budget in INR? You can also type 'skip'."

    elif step == "budget":
        if answer.strip().lower() == "skip":
            student["budget"] = None
            st.session_state.step = "intent"
            reply = "No problem. How serious are you about starting a course? Type high, medium or low."
        else:
            try:
                budget = float(answer.replace(",", "").strip())
                if budget < 0:
                    reply = "Budget cannot be negative. Please enter a valid amount or type 'skip'."
                else:
                    student["budget"] = budget
                    st.session_state.step = "intent"
                    reply = "How serious are you about starting a course? Type high, medium or low."
            except ValueError:
                reply = "Please enter your budget as a number, such as 25000, or type 'skip'."

    elif step == "intent":
        intent = answer.strip().lower()
        if intent not in ["high", "medium", "low"]:
            reply = "Please enter high, medium or low."
        else:
            student["intent_level"] = intent
            st.session_state.step = "message"
            reply = "Almost done! Is there anything specific you would like to know about your learning options?"

    elif step == "message":
        try:
            manager = ManagerAgent()
            result = manager.run(student, answer.strip())

            st.session_state.workflow_result = result
            st.session_state.step = "completed"

            reply = "Thank you! I've analysed your information. Your course recommendations and lead assessment are ready below."

        except Exception as error:
            reply = f"I encountered an error while processing your details: {error}"

    else:
        reply = "This conversation is complete. Select 'Start new conversation' to begin again."

    st.session_state.messages.append({
        "role": "assistant",
        "content": reply
    })


def reset_conversation():
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Hello! Welcome to Knowletive. May I know your full name?"
        }
    ]

    st.session_state.student = {}
    st.session_state.step = "name"
    st.session_state.workflow_result = None



# Show conversation only on AI Student Assistant page

# Show conversation only on AI Student Assistant page

if page == "AI Student Assistant":

    st.markdown("""
    <style>
    .assistant-hero {
        background: linear-gradient(120deg, #30277D, #6557D9, #8879EF);
        padding: 30px;
        border-radius: 18px;
        color: white;
        margin-bottom: 22px;
    }

    .assistant-hero h1 {
        color: white !important;
        font-size: 30px;
        margin-bottom: 8px;
    }

    .assistant-hero p {
        color: #F0EEFF;
        font-size: 15px;
        margin-bottom: 0;
    }

    .assistant-section {
        color: #5145CD;
        font-weight: 750;
        margin-top: 15px;
    }

    .assistant-note {
        background: #F5F3FF;
        border: 1px solid #E7E2FF;
        border-radius: 12px;
        padding: 14px;
        color: #5145CD;
        margin-bottom: 15px;
    }
    </style>
    """, unsafe_allow_html=True)

    # Premium page header
    st.markdown("""
    <div class="assistant-hero">
        <h1>🤖 Your AI Student Assistant</h1>
        <p>
            Your personal learning companion. Explore courses,
            discover career paths and get guidance through an
            intelligent multi-agent experience.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("""
    <div class="assistant-note">
        <b>How it works:</b> Chat with the assistant.
        Our AI agents will understand your goals, recommend
        relevant courses and assess your learning requirements.
    </div>
    """, unsafe_allow_html=True)

    # Conversation controls
    control_col1, control_col2 = st.columns([3, 1])

    with control_col1:
        st.markdown("### Your Conversation")
        st.caption("Share your interests and learning goals.")

    with control_col2:
        st.write("")
        st.button(
            "＋ New Chat",
            on_click=reset_conversation,
            use_container_width=True
        )

    # Chat interface
    with st.container(border=True):

        # Create chat input before checking its value
        user_input = st.chat_input(
            "Tell us about your learning goals...",
            key="student_assistant_chat_input"
        )

        # Process student response
        if user_input is not None and user_input.strip():

            st.session_state.messages.append({
                "role": "user",
                "content": user_input
            })

            process_response(user_input)

        # Display conversation
        if st.session_state.messages:

            for message in st.session_state.messages:

                with st.chat_message(message["role"]):
                    st.write(message["content"])

        else:
            st.info(
                "👋 Welcome! Start by sharing your name and "
                "what you would like to learn."
            )

    # Agent analysis
    result = st.session_state.workflow_result

    if result:

        st.divider()

        st.markdown("## Your AI Student Analysis")
        st.caption(
            "Insights generated through the Knowletive multi-agent system."
        )

        # Engagement Agent
        with st.container(border=True):

            st.markdown("### 💬 01 · Student Engagement")

            st.write(result.get(
                "engagement_response",
                "No response available."
            ))

        # Course Recommendation Agent
        with st.container(border=True):

            st.markdown("### 🎯 02 · Course Recommendations")

            recommended_courses = result.get(
                "recommended_courses", []
            )

            if recommended_courses:

                for index, course in enumerate(recommended_courses, 1):

                    st.markdown(
                        f"**{index}. 📘 {course}**"
                    )

            else:
                st.info("No matching courses found.")

            with st.expander("View recommendation details"):
                st.write(
                    result.get("recommendation_text", "")
                )

        # Lead Capture Agent
        with st.container(border=True):

            st.markdown("### 📝 03 · Student Registration")

            capture = result.get("capture_result", {})

            if capture.get("success"):

                st.success(
                    capture.get(
                        "message",
                        "Lead captured successfully."
                    )
                )

                st.write(
                    f"**Lead ID:** {capture.get('lead_id')}"
                )

            else:

                st.error(
                    capture.get(
                        "message",
                        "Lead capture failed."
                    )
                )

        # Lead Qualification Agent
        with st.container(border=True):

            st.markdown("### 📊 04 · Lead Qualification")

            qualification = result.get("qualification_result")

            if qualification:

                col1, col2 = st.columns(2)

                col1.metric(
                    "Lead Score",
                    f"{qualification['lead_score']}/100"
                )

                col2.metric(
                    "Lead Category",
                    qualification["lead_category"]
                )

                st.markdown("**Qualification Reasons**")

                for reason in qualification.get("reasons", []):
                    st.write(f"✓ {reason}")

            else:
                st.info(
                    "Lead qualification was not run."
                )

    else:

        st.divider()

        st.markdown("### What your assistant can help with")

        feature1, feature2, feature3 = st.columns(3)

        with feature1:
            with st.container(border=True):
                st.markdown("#### 🎓 Course Discovery")
                st.caption(
                    "Find learning programmes based on your interests."
                )

        with feature2:
            with st.container(border=True):
                st.markdown("#### 🚀 Career Guidance")
                st.caption(
                    "Explore possible career directions and skills."
                )

        with feature3:
            with st.container(border=True):
                st.markdown("#### 🧠 AI Assessment")
                st.caption(
                    "Get recommendations and a student lead assessment."
                )


st.divider()

st.caption(
    "Demonstration only. Course information and fees are fictional, "
    "not verified Knowletive offerings. Use test contact details."
)


# ==========================================
# PAGE 6: PREMIUM LEAD MANAGEMENT
# ==========================================

if page == "Lead Management":

    st.markdown("""
    <style>
    .lead-hero {
        background: linear-gradient(120deg, #30277D, #6557D9, #8879EF);
        padding: 30px;
        border-radius: 18px;
        color: white;
        margin-bottom: 25px;
    }

    .lead-hero h1 {
        color: white !important;
        margin-bottom: 8px;
    }

    .lead-hero p {
        color: #F0EEFF;
        margin: 0;
    }
    </style>
    """, unsafe_allow_html=True)

    # Database connection
    database_path = (
        Path(__file__).resolve().parent.parent
        / "database"
        / "knowletive.db"
    )

    lead_agent = LeadCaptureAgent()

    # Page header
    st.markdown("""
    <div class="lead-hero">
        <h1>📈 Lead Management Centre</h1>
        <p>
            Track prospective students, manage follow-ups,
            monitor qualification and improve student conversion.
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Retrieve leads and latest qualification
    with sqlite3.connect(database_path) as conn:

        conn.row_factory = sqlite3.Row

        lead_options = conn.execute("""
            SELECT
                leads.id,
                leads.name,
                leads.email,
                leads.phone,
                leads.status,
                (
                    SELECT lead_score
                    FROM lead_qualification
                    WHERE lead_qualification.lead_id = leads.id
                    ORDER BY id DESC
                    LIMIT 1
                ) AS lead_score,
                (
                    SELECT lead_category
                    FROM lead_qualification
                    WHERE lead_qualification.lead_id = leads.id
                    ORDER BY id DESC
                    LIMIT 1
                ) AS lead_category
            FROM leads
            ORDER BY leads.id DESC
        """).fetchall()

    lead_options = [dict(row) for row in lead_options]

    # Lead overview
    st.markdown("## Lead Overview")

    total_leads = len(lead_options)

    new_leads = sum(
        1 for lead in lead_options
        if lead["status"] == "New"
    )

    contacted_leads = sum(
        1 for lead in lead_options
        if lead["status"] == "Contacted"
    )

    converted_leads = sum(
        1 for lead in lead_options
        if lead["status"] == "Converted"
    )

    hot_leads = sum(
        1 for lead in lead_options
        if lead["lead_category"] == "Hot"
    )

    metric1, metric2, metric3 = st.columns(3)

    metric1.metric("Total Leads", total_leads)
    metric2.metric("New Leads", new_leads)
    metric3.metric("Contacted", contacted_leads)

    metric4, metric5 = st.columns(2)

    metric4.metric("Converted", converted_leads)
    metric5.metric("Hot Leads", hot_leads)

    st.divider()

    if lead_options:

        # Lead selection
        st.markdown("## Manage Student Leads")

        lead_lookup = {
            f"{lead['name']} | {lead['email']} | ID: {lead['id']}":
            lead["id"]
            for lead in lead_options
        }

        selected_lead = st.selectbox(
            "Select a student",
            list(lead_lookup.keys())
        )

        selected_lead_id = lead_lookup[selected_lead]

        selected_lead_data = next(
            lead for lead in lead_options
            if lead["id"] == selected_lead_id
        )

        # Selected lead profile
        with st.container(border=True):

            st.markdown(
                f"### 👤 {selected_lead_data['name']}"
            )

            col1, col2, col3 = st.columns(3)

            col1.write(
                "**Email**\n\n" +
                str(selected_lead_data["email"])
            )

            col2.write(
                "**Phone**\n\n" +
                str(selected_lead_data["phone"] or "Not provided")
            )

            col3.write(
                "**Current Status**\n\n" +
                str(selected_lead_data["status"])
            )

            st.divider()

            score = selected_lead_data["lead_score"]
            category = selected_lead_data["lead_category"]

            col1, col2 = st.columns(2)

            col1.metric(
                "Qualification Score",
                f"{score}/100" if score is not None else "Not assessed"
            )

            col2.metric(
                "Lead Category",
                category or "Not assessed"
            )

        # Status management
        st.markdown("## Update Lead Status")

        status_options = [
            "New",
            "Contacted",
            "Follow-up",
            "Converted",
            "Lost"
        ]

        current_status = selected_lead_data["status"]

        new_status = st.selectbox(
            "Choose new status",
            status_options,
            index=(
                status_options.index(current_status)
                if current_status in status_options else 0
            ),
            key=f"lead_status_{selected_lead_id}"
        )

        follow_up_notes = st.text_area(
            "Counsellor Follow-up Notes",
            placeholder=(
                "Record the conversation, student requirements "
                "or next follow-up action..."
            ),
            key=f"lead_notes_{selected_lead_id}"
        )

        if st.button(
            "Save Lead Updates",
            use_container_width=True
        ):

            result = lead_agent.update_lead_status(
                selected_lead_id,
                new_status,
                follow_up_notes
            )

            if result["success"]:

                st.success(result["message"])
                st.rerun()

            else:

                st.error(result["message"])

        st.divider()

        # Lead status history
        st.markdown("## Lead Activity History")

        history = lead_agent.get_lead_status_history(
            selected_lead_id
        )

        if history:

            st.dataframe(
                history,
                use_container_width=True,
                hide_index=True
            )

        else:

            st.info(
                "No status changes have been recorded for this student."
            )

    else:

        st.info(
            "No student records are available yet. "
            "New leads will appear here after registration."
        )

    st.caption(
        "Knowletive CRM demonstration · "
        "Student information is stored in the local SQLite database."
    )
