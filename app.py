import streamlit as st
from PyPDF2 import PdfReader
import pandas as pd
import re
from io import BytesIO
import plotly.express as px

st.set_page_config(
    page_title="eHire AI V10",
    page_icon="📄",
    layout="wide"
)

st.title("eHire AI V10")
st.write("AI-Powered Resume Screening & Candidate Evaluation Platform")

job_description = st.text_area(
    "Paste Job Description Here"
)

resumes = st.file_uploader(
    "Upload Resumes",
    type=["pdf"],
    accept_multiple_files=True
)

skills = [
    "Java",
    "Python",
    "SQL",
    "HTML",
    "CSS",
    "AWS",
    "Networking",
    "AI",
    "Data Science",
    "IoT",
    "Cyber Security",
    "CCNA",
    "Windows Server",
    "Troubleshooting",
    "Docker",
    "Linux",
    "Debugging"
]

results = []
if resumes and job_description.strip():

    for resume in resumes:

        try:

            reader = PdfReader(resume)

            text = ""

            for page in reader.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text

            lines = text.split("\n")

            name = (
                lines[0].strip()
                if len(lines) > 0
                else "Not Found"
            )

            email_match = re.search(
                r'[\w\.-]+@[\w\.-]+\.\w+',
                text
            )

            email = (
                email_match.group()
                if email_match
                else "Not Found"
            )

            matched_skills = []

            for skill in skills:

                if (
                    skill.lower() in text.lower()
                    and skill.lower() in job_description.lower()
                ):
                    matched_skills.append(skill)

            missing_skills = []

            for skill in skills:

                if (
                    skill.lower() in job_description.lower()
                    and skill not in matched_skills
                ):
                    missing_skills.append(skill)

            jd_skill_count = sum(
                1
                for skill in skills
                if skill.lower() in job_description.lower()
            )

            score = (
                int((len(matched_skills) / jd_skill_count) * 100)
                if jd_skill_count > 0
                else 0
            )

            if score >= 80:
                recommendation = "SHORTLIST"
            elif score >= 50:
                recommendation = "REVIEW"
            else:
                recommendation = "REJECT"

            results.append({
                "Candidate": name,
                "Email": email,
                "Matched Skills": len(matched_skills),
                "Missing Skills": len(missing_skills),
                "Matched Skills List": ", ".join(matched_skills),
                "Missing Skills List": ", ".join(missing_skills),
                "Score": score,
                "Recommendation": recommendation
            })

        except Exception as e:

            st.error(
                f"Error processing {resume.name}: {e}"
            )
if len(results) > 0:

    df = pd.DataFrame(results)

    df = df.sort_values(
        by="Score",
        ascending=False
    )

    st.subheader("📊 Candidate Ranking")

    st.dataframe(
        df,
        use_container_width=True
    )

    st.subheader("📈 Analytics Dashboard")

    total_candidates = len(df)

    shortlisted = len(
        df[df["Recommendation"] == "SHORTLIST"]
    )

    review = len(
        df[df["Recommendation"] == "REVIEW"]
    )

    rejected = len(
        df[df["Recommendation"] == "REJECT"]
    )

    avg_score = round(
        df["Score"].mean(),
        2
    )

    col1, col2, col3, col4, col5 = st.columns(5)

    col1.metric("Candidates", total_candidates)
    col2.metric("Shortlisted", shortlisted)
    col3.metric("Review", review)
    col4.metric("Rejected", rejected)
    col5.metric("Avg Score", f"{avg_score}%")

    st.subheader("📊 Candidate Score Comparison")

    fig = px.bar(
        df,
        x="Candidate",
        y="Score",
        text="Score",
        title="Candidate Scores"
    )

    st.plotly_chart(
        fig,
        use_container_width=True,
        key="candidate_score_chart"
    )

    top_candidate = df.iloc[0]

    st.subheader("🎯 ATS Score Meter")

    ats_score = top_candidate["Score"]

    st.progress(
        ats_score / 100
    )

    if ats_score >= 80:

        st.success(
            "Excellent ATS Match"
        )

    elif ats_score >= 50:

        st.warning(
            "Average ATS Match"
        )

    else:

        st.error(
            "Poor ATS Match"
        )

    st.success(
        f"""
🏆 Top Candidate

Name: {top_candidate['Candidate']}

Score: {top_candidate['Score']}%

Recommendation: {top_candidate['Recommendation']}
"""
    )
    excel_file = BytesIO()

    with pd.ExcelWriter(
        excel_file,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            index=False,
            sheet_name="Candidates"
        )

    excel_file.seek(0)

    st.download_button(
        label="📥 Download Candidate Report",
        data=excel_file,
        file_name="candidate_ranking.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

    st.subheader("🤖 AI Hiring Assessment")

    for candidate in results:

        score = candidate["Score"]

        if score >= 80:

            assessment = """
Strong alignment with job requirements.
Candidate demonstrates relevant technical skills and is ready for interview evaluation.
"""

        elif score >= 50:

            assessment = """
Candidate has partial alignment with the role.
Additional technical evaluation is recommended before shortlisting.
"""

        else:

            assessment = """
Candidate currently lacks several required skills for this position.
Further training or experience is recommended before consideration.
"""

        st.info(
            f"""
Candidate: {candidate['Candidate']}

Score: {score}%

Recommendation: {candidate['Recommendation']}

Assessment:
{assessment}
"""
        )

    st.subheader("🛠 Skill Gap Analysis")

    for candidate in results:

        st.markdown(
            f"### {candidate['Candidate']}"
        )

        if candidate["Matched Skills List"]:

            st.success(
                f"✅ Matched Skills: {candidate['Matched Skills List']}"
            )

        if candidate["Missing Skills List"]:

            st.error(
                f"❌ Missing Skills: {candidate['Missing Skills List']}"
            )

        else:

            st.success(
                "✅ No Missing Skills Found"
            )
    st.subheader("🎤 JD-Based Interview Question Generator")

    jd_questions = {

        "java": [
            "What is Polymorphism in Java?",
            "Difference between JDK and JRE?"
        ],

        "python": [
            "Difference between List and Tuple?",
            "Explain Python Dictionaries."
        ],

        "sql": [
            "What is a Primary Key?",
            "Difference between DELETE and TRUNCATE?"
        ],

        "aws": [
            "What is EC2?",
            "Difference between EC2 and S3?"
        ],

        "networking": [
            "What is DNS?",
            "Explain the OSI Model."
        ],

        "ai": [
            "What is Machine Learning?",
            "Difference between AI and Deep Learning?"
        ],

        "html": [
            "Difference between HTML and HTML5?",
            "What are Semantic Tags?"
        ],

        "css": [
            "Difference between Flexbox and Grid?",
            "What is Responsive Design?"
        ],

        "linux": [
            "What is chmod?",
            "What is a Linux process?"
        ],

        "docker": [
            "What is Docker?",
            "Difference between Image and Container?"
        ],

        "cyber security": [
            "What is Phishing?",
            "Explain CIA Triad."
        ],

        "debugging": [
            "How do you debug a software issue?",
            "What debugging tools have you used?"
        ]
    }

    detected_jd_skills = []

    for skill in jd_questions.keys():

        if skill in job_description.lower():

            detected_jd_skills.append(skill)

    for candidate in results:

        st.markdown(
            f"### 🎯 {candidate['Candidate']}"
        )

        for skill in detected_jd_skills:

            st.write(f"**{skill.upper()} Questions:**")

            for question in jd_questions[skill]:

                st.write(f"- {question}")
