import streamlit as st
import requests

st.set_page_config(page_title="Resume Scanner", layout="wide")

st.title("📄 AI Resume Scanner")

# ---------------- MODE SELECTION ----------------
mode = st.radio(
    "Select Mode",
    ["Single Resume Analysis", "Multiple Resume Ranking"]
)

# =====================================================
# 🔹 SINGLE RESUME MODE
# =====================================================
if mode == "Single Resume Analysis":

    uploaded_file = st.file_uploader("Upload Resume PDF", type=["pdf"])

    if uploaded_file:

        if st.button("Analyze Resume"):

            with st.spinner("Analyzing Resume..."):

                try:
                    files = {"file": uploaded_file}

                    response = requests.post(
                        "http://127.0.0.1:8000/analyze-resume/",
                        files=files
                    )

                    data = response.json()

                    st.success("Analysis Complete ✅")

                    # ---------- BASIC INFO ----------
                    st.subheader("👤 Basic Information")
                    st.write(f"**Name:** {data.get('name', 'Not Found')}")
                    st.write(f"**Email:** {data.get('email', 'Not Found')}")
                    st.write(f"**Phone:** {data.get('phone', 'Not Found')}")

                    # ---------- ATS SCORE ----------
                    st.subheader("📊 ATS Score")
                    score = data.get("ats_score", 0)

                    st.progress(score / 100)
                    st.write(f"**Score: {score}/100**")

                    if score >= 80:
                        st.success("Excellent Resume 🚀")
                    elif score >= 60:
                        st.warning("Good Resume, can improve 👍")
                    else:
                        st.error("Needs Improvement ⚠️")

                    # ---------- SKILLS ----------
                    st.subheader("🛠 Skills Extracted")
                    skills = data.get("skills", [])

                    if skills:
                        cols = st.columns(3)
                        for i, skill in enumerate(skills):
                            cols[i % 3].write(f"✔ {skill}")
                    else:
                        st.write("No skills detected")

                    # ---------- SUGGESTIONS ----------
                    st.subheader("💡 Improvement Suggestions")
                    suggestions = data.get("suggestions", [])

                    if suggestions:
                        for s in suggestions:
                            st.write(f"• {s}")
                    else:
                        st.write("No suggestions available")

                    # ---------- 🔥 JOB RECOMMENDATIONS (NEW SECTION) ----------
                    st.subheader("💼 Recommended Jobs (AI Matching)")

                    job_recommendations = data.get("job_recommendations", [])

                    if job_recommendations:

                        for job in job_recommendations:

                            st.markdown(
                                f"""
                                <div style="
                                    background-color:#1f1f1f;
                                    padding:15px;
                                    border-radius:12px;
                                    margin-bottom:10px;
                                    color:white;
                                    box-shadow:0px 2px 6px rgba(0,0,0,0.3);
                                ">
                                    <h4>💼 {job.get('job_title')}</h4>
                                    <b>Match Score:</b> {job.get('match_score')}%
                                    <br><br>
                                    <b>Required Skills:</b> {job.get('skills')}
                                    <br><br>
                                    <b>Description:</b> {job.get('description')}
                                </div>
                                """,
                                unsafe_allow_html=True
                            )

                    else:
                        st.write("No job recommendations found")

                    # ---------- DEBUG ----------
                    with st.expander("📄 Resume Text (Debug)"):

                        resume_text = data.get("text")

                        if resume_text:
                            st.write(resume_text[:1000])
                        else:
                            st.write("No text available")

                except Exception as e:
                    st.error(f"API Error: {e}")

# =====================================================
# 🔹 MULTIPLE RESUME RANKING MODE
# =====================================================
else:

    uploaded_files = st.file_uploader(
        "Upload Multiple Resumes",
        type=["pdf"],
        accept_multiple_files=True
    )

    if uploaded_files:

        if st.button("Analyze & Rank Resumes"):

            with st.spinner("Processing resumes..."):

                try:
                    files = [("files", file) for file in uploaded_files]

                    response = requests.post(
                        "http://127.0.0.1:8000/analyze-multiple/",
                        files=files
                    )

                    data = response.json()

                    st.success("Ranking Complete ✅")

                    candidates = data.get("ranked_candidates", [])

                    # ================= LEADERBOARD =================
                    st.markdown("## 🏆 Resume Leaderboard")

                    # 🔥 TOP 3 HIGHLIGHT
                    if candidates:
                        top3 = candidates[:3]
                        cols = st.columns(3)

                        medals = ["🥇", "🥈", "🥉"]

                        for i, c in enumerate(top3):
                            with cols[i]:
                                st.markdown(f"### {medals[i]}")
                                st.markdown(f"**{c.get('name', 'N/A')}**")
                                st.progress(c.get("ats_score", 0) / 100)
                                st.write(f"Score: {c.get('ats_score', 0)}")

                    st.divider()

                    # 🔥 FULL LEADERBOARD
                    st.markdown("### 📊 Full Rankings")

                    for i, candidate in enumerate(candidates, start=1):

                        bg = "#FFC107" if i % 2 == 0 else "#FFD54F"

                        st.markdown(
                            f"""
                            <div style="
                                background-color:{bg};
                                padding:15px;
                                border-radius:12px;
                                margin-bottom:10px;
                                box-shadow:0px 2px 6px rgba(0,0,0,0.1);
                            ">
                                <b style="font-size:18px;">#{i}</b> &nbsp;&nbsp;
                                <b>{candidate.get('name', 'N/A')}</b>
                                <br><br>
                                <b>Score:</b> {candidate.get('ats_score', 0)} / 100
                                <br>
                                <b>Skills:</b> {', '.join(candidate.get('skills', []))}
                                <br>
                                <b>Role:</b> {candidate.get('predicted_role', 'N/A')}
                            </div>
                            """,
                            unsafe_allow_html=True
                        )

                except Exception as e:
                    st.error(f"API Error: {e}")




















