import streamlit as st
import PyPDF2
import re
import plotly.express as px
import database
import pandas as pd

from google import genai

client = genai.Client(
    api_key=st.secrets["GEMINI_API_KEY"]
)

# Page configuration
st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)

st.markdown("""
<style>

.stApp {
    background-color: #0E1117 !important;
    color: white !important;
}

[data-testid="stAppViewContainer"] {
    background-color: #0E1117 !important;
}

[data-testid="stHeader"] {
    background-color: #0E1117;
}

h1 {
    color: red !important;
}

h2, h3, p, label {
    color: white !important;
}

.stButton>button {
    background-color: #24527A;
    color: white;
    border-radius: 8px;
    padding: 10px 20px;
}

</style>
""", unsafe_allow_html=True)



# Title
st.title("🤖 AI-Based Resume Analyzer")

st.write(
    "Upload your resume and analyse your skills "
    "to find suitable job opportunities."
)

st.divider()

# Sidebar
st.sidebar.title("Navigation")
# Login and Registration System

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if not st.session_state.logged_in:

    st.title("🔐 AI Resume Analyzer")

    choice = st.selectbox(
        "Choose an option",
        ["Login", "Register"]
    )

    username = st.text_input("Username")

    password = st.text_input(
        "Password",
        type="password"
    )

    if choice == "Register":

        if st.button("Create Account"):

            if username.strip() and password:

                result = database.register_user(
                    username,
                    password
                )

                if result:
                    st.success("Registration successful! Please login.")

                else:
                    st.error("Username already exists.")

            else:
                st.warning("Enter username and password.")

    else:

        if st.button("Login"):

            user = database.login_user(
                username,
                password
            )

            if user:

                st.session_state.logged_in = True
                st.session_state.username = username

                st.success("Login successful!")

                st.rerun()

            else:

                st.error("Invalid username or password.")

    st.stop()

st.sidebar.success(
    f"Welcome, {st.session_state.username}"
)

if st.sidebar.button("Logout"):

    st.session_state.logged_in = False
    st.session_state.username = ""

    st.rerun()

menu = st.sidebar.selectbox(
    "Select Option",
    [
        "Home",
        "Resume Analysis",
        "Analysis History",
        "About"
    ]
 )


# Home page
if menu == "Home":

    st.header("Welcome to Resume Analyzer")

    st.write("""
    This application helps candidates analyse their resumes.

    Features:
    - Resume Upload
    - Resume Analysis
    - Skills Detection
    - ATS Score
    - Job Matching
    - Improvement Suggestions
    """)

    st.success("Welcome! Upload your resume to get started.")

# Resume Analysis
elif menu == "Resume Analysis":

    st.header("Upload Your Resume")

    uploaded_file = st.file_uploader(
        "Upload PDF Resume",
        type=["pdf"]
    )

    if uploaded_file is not None:

        try:
            reader = PyPDF2.PdfReader(uploaded_file)

            resume_text = ""

            for page in reader.pages:
                resume_text += page.extract_text() or ""

            if not resume_text.strip():
                st.error("No readable text was found in the uploaded PDF.")
                st.stop()

        except Exception as exc:
            st.error(f"Unable to read the PDF: {exc}")
            st.stop()

        st.success("Resume uploaded successfully!")

        st.subheader("Extracted Resume Information")

        st.text_area(
            "Resume Content",
            resume_text,
            height=250
        )

        # Skills detection
        skills = [
            "python", "java", "sql", "html",
            "css", "javascript", "machine learning",
            "communication", "leadership",
            "excel", "power bi", "data analysis"
        ]

        found_skills = []

        for skill in skills:

            if re.search(
                r"\b" + re.escape(skill) + r"\b",
                resume_text,
                re.IGNORECASE
            ):
                found_skills.append(skill)

        st.subheader("Skills Identified")

        if found_skills:

            st.write(", ".join(found_skills))

        else:

            st.warning("No matching skills found.")

        st.divider()

        st.header("💼 Recommended Job Roles")

        # Job role and required skills
        job_roles = {

            "Python Developer": [
                "python", "sql", "problem solving"
            ],

            "Data Analyst": [
                "python", "sql", "excel",
                "data analysis", "power bi"
            ],

            "Machine Learning Engineer": [
                "python", "machine learning", "sql"
            ],

            "Web Developer": [
                "html", "css", "javascript"
            ],

            "SQL Developer": [
                "sql", "python"
            ],

            "Business Analyst": [
                "communication", "excel",
                "sql", "problem solving"
            ]
        }

        recommendations = []

        for role, required_skills in job_roles.items():

            matched = [
                skill for skill in required_skills
                if skill in found_skills
            ]

            match_percentage = (
                len(matched) / len(required_skills)
            ) * 100

            if match_percentage > 0:

                recommendations.append(
                    (role, match_percentage, matched)
                )

        recommendations.sort(
            key=lambda x: x[1],
            reverse=True
        )

        if recommendations:

            for role, percentage, matched in recommendations:

                with st.expander(role):

                    st.metric(
                        "Skill Match",
                        f"{percentage:.1f}%"
                    )

                    st.write("Matched Skills:")

                    st.write(", ".join(matched))

        else:

            st.warning(
                "Add more skills to your resume "
                "to receive job recommendations."
            )

        st.divider()

        st.subheader("🎯 Job Description Matching")

        job_description = st.text_area(
            "Enter Job Description",
            height=150,
            placeholder="Paste the job requirements here..."
        )

        if st.button("Calculate ATS Score"):

            if job_description.strip():

                job_skills = []

                for skill in skills:

                    if re.search(
                        r"\b" + re.escape(skill) + r"\b",
                        job_description,
                        re.IGNORECASE
                    ):
                        job_skills.append(skill)

                matched_skills = [
                    skill for skill in job_skills
                    if skill in found_skills
                ]

                if job_skills:

                    score = (
                        len(matched_skills) /
                        len(job_skills)
                    ) * 100

                    st.metric(
                        "Resume Matching Score",
                        f"{score:.2f}%"
                    )

                    st.write("### Matched Skills")

                    st.write(matched_skills)

                    missing_skills = [
                        skill for skill in job_skills
                        if skill not in found_skills
                    ]

                    st.write("### Missing Skills")

                    if missing_skills:
                        st.warning(missing_skills)
                    else:
                        st.success("All identified job skills match!")

                    st.divider()

                    st.subheader("📊 Skill Analysis Dashboard")

                    chart_data = {
                        "Category": ["Matched Skills", "Missing Skills"],
                        "Count": [len(matched_skills), len(missing_skills)]
                    }

                    fig = px.pie(
                        names=chart_data["Category"],
                        values=chart_data["Count"],
                        title="Resume Skill Analysis",
                        hole=0.4
                    )

                    st.plotly_chart(fig, use_container_width=True)

                    st.subheader("📋 Resume Performance")

                    col1, col2, col3 = st.columns(3)

                    col1.metric("ATS Matching", f"{score:.1f}%")
                    col2.metric("Matched Skills", len(matched_skills))
                    col3.metric("Missing Skills", len(missing_skills))

                    st.divider()

                    st.subheader("🤖 Resume Improvement Recommendations")

                    suggestions = []

                    if missing_skills:
                        suggestions.append(
                            "Consider learning these missing skills: "
                            + ", ".join(missing_skills)
                        )

                    if len(resume_text.split()) < 100:
                        suggestions.append(
                            "Your resume contains limited information. "
                            "Consider adding more relevant details."
                        )

                    if not re.search(r"\S+@\S+\.\S+", resume_text):
                        suggestions.append(
                            "Add a professional email address to your resume."
                        )

                    if not re.search(
                        r"education|degree|bachelor|university|college",
                        resume_text,
                        re.IGNORECASE
                    ):
                        suggestions.append(
                            "Include your educational qualifications."
                        )

                    if suggestions:
                        for i, suggestion in enumerate(suggestions, 1):
                            st.warning(f"{i}. {suggestion}")
                    else:
                        st.success(
                            "Your resume meets the basic checks. "
                            "Continue improving it with relevant achievements."
                        )

                    st.divider()

                    st.subheader("📥 Download Analysis Report")

                    database.save_analysis(
                        uploaded_file.name,
                        score,
                        matched_skills,
                        missing_skills
                    )

                    report = f"""
====================================
       AI RESUME ANALYZER
====================================

RESUME ANALYSIS REPORT

ATS MATCHING SCORE: {score:.2f}%


MATCHED SKILLS:
{', '.join(matched_skills)}

MISSING SKILLS:
{', '.join(missing_skills)}

TOTAL MATCHED SKILLS: {len(matched_skills)}

TOTAL MISSING SKILLS: {len(missing_skills)}

------------------------------------
Generated by AI Resume Analyzer
====================================
"""

                    st.download_button(
                        label="Download Resume Report",
                        data=report,
                        file_name="Resume_Analysis_Report.txt",
                        mime="text/plain"
                    )

                else:
                    st.warning(
                        "No supported skills found in the job description."
                    )

            else:
                st.error("Please enter a job description.")

# About page
elif menu == "About":

    st.header("About This Project")

    st.write("""
    AI-Based Resume Analyzer is a Python-based

    application designed to analyse resumes.

    It helps candidates understand their skills

    and improve their resumes.
    """)
elif menu == "Analysis History":

    st.header("📊 Resume Analysis History")

    history = database.get_history()

    if history:

        st.success("Previous analysis records found!")

        df = pd.DataFrame(
            history,
            columns=[
                "ID",
                "Resume Name",
                "ATS Score",
                "Matched Skills",
                "Missing Skills"
            ]
        )

        st.dataframe(
            df,
            use_container_width=True
        )

        st.subheader("ATS Score Overview")

        average_score = df["ATS Score"].mean()

        highest_score = df["ATS Score"].max()

        col1, col2 = st.columns(2)

        col1.metric(
            "Average ATS Score",
            f"{average_score:.2f}%"
        )

        col2.metric(
            "Highest ATS Score",
            f"{highest_score:.2f}%"
        )

        st.bar_chart(
            df.set_index("Resume Name")["ATS Score"]
        )

    else:

        st.info("No previous analysis records available.")