import streamlit as st
from parser import extract_resume_text, clean_text
from analyzer import analyze_match

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="ATS Resume Matcher",
    page_icon="📄",
    layout="wide"
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .score-box {
        text-align: center;
        padding: 24px;
        border-radius: 12px;
        margin: 12px 0;
    }
    .keyword-pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        margin: 4px;
        font-size: 14px;
    }
    .matched { background-color: #d4edda; color: #155724; }
    .missing { background-color: #f8d7da; color: #721c24; }
    .tip-box {
        background-color: #fff3cd;
        border-left: 4px solid #ffc107;
        padding: 12px 16px;
        border-radius: 4px;
        margin: 12px 0;
    }
    .section-header {
        font-size: 18px;
        font-weight: 600;
        margin: 20px 0 10px 0;
        padding-bottom: 6px;
        border-bottom: 2px solid #e0e0e0;
    }
</style>
""", unsafe_allow_html=True)

# ── Header ─────────────────────────────────────────────────────────────────────
st.title("📄 ATS Resume Matcher")
st.markdown(
    "Upload your resume and paste a job description to see how well you match — "
    "and exactly how to improve your score."
)
st.divider()

# ── Input Section ──────────────────────────────────────────────────────────────
col_left, col_right = st.columns(2)

with col_left:
    st.subheader("Your Resume")
    resume_file = st.file_uploader(
        "Upload PDF resume",
        type=["pdf"],
        help="Only PDF format is supported"
    )
    if resume_file:
        st.success(f"✅ Uploaded: {resume_file.name}")

with col_right:
    st.subheader("Job Description")
    jd_text = st.text_area(
        "Paste the full job description here",
        height=220,
        placeholder="Copy and paste the complete job description from LinkedIn, Naukri, or any job portal..."
    )
    if jd_text:
        word_count = len(jd_text.split())
        st.caption(f"{word_count} words pasted")

st.divider()

# ── Analyze Button ─────────────────────────────────────────────────────────────
analyze_clicked = st.button(
    "🔍 Analyze My Resume",
    type="primary",
    disabled=not (resume_file and jd_text),
    use_container_width=True
)

if not resume_file or not jd_text:
    st.caption("⬆️ Upload your resume and paste a job description to enable analysis.")

# ── Analysis Logic ─────────────────────────────────────────────────────────────
if analyze_clicked:
    try:
        # Step 1: Extract resume text
        with st.spinner("Reading your resume..."):
            resume_text = extract_resume_text(resume_file)
            resume_text = clean_text(resume_text)

        if not resume_text:
            st.error("Could not extract text from your PDF. Make sure it's a text-based PDF, not a scanned image.")
            st.stop()

        # Step 2: Call LLM
        with st.spinner("Analyzing match with AI... this takes 10-20 seconds..."):
            result = analyze_match(resume_text, jd_text)

        # ── Results ────────────────────────────────────────────────────────────
        st.success("Analysis complete!")
        st.divider()

        # Score Section
        score = result["score"]
        if score >= 75:
            score_color = "#28a745"
            score_label = "Strong Match 🟢"
        elif score >= 50:
            score_color = "#fd7e14"
            score_label = "Moderate Match 🟡"
        else:
            score_color = "#dc3545"
            score_label = "Weak Match 🔴"

        score_col, info_col = st.columns([1, 2])

        with score_col:
            st.markdown(
                f"""
                <div class="score-box" style="background-color: {score_color}22; border: 2px solid {score_color};">
                    <div style="font-size: 56px; font-weight: 700; color: {score_color};">{score}</div>
                    <div style="font-size: 18px; color: {score_color}; font-weight: 600;">/ 100</div>
                    <div style="font-size: 14px; margin-top: 8px; color: #444;">{score_label}</div>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.progress(score / 100)

        with info_col:
            st.markdown("**Why this score?**")
            st.write(result.get("score_reason", ""))
            st.markdown("**Overall Assessment**")
            st.write(result.get("summary", ""))

        # Top Tip
        if result.get("top_tip"):
            st.markdown(
                f'<div class="tip-box">💡 <strong>Top Action:</strong> {result["top_tip"]}</div>',
                unsafe_allow_html=True
            )

        st.divider()

        # Keywords Section
        kw_col1, kw_col2 = st.columns(2)

        with kw_col1:
            st.markdown('<div class="section-header">✅ Matched Keywords</div>', unsafe_allow_html=True)
            matched = result.get("matched_keywords", [])
            if matched:
                pills_html = "".join(
                    f'<span class="keyword-pill matched">{kw}</span>'
                    for kw in matched
                )
                st.markdown(pills_html, unsafe_allow_html=True)
            else:
                st.write("No strong keyword matches found.")

        with kw_col2:
            st.markdown('<div class="section-header">❌ Missing Keywords</div>', unsafe_allow_html=True)
            missing = result.get("missing_keywords", [])
            if missing:
                pills_html = "".join(
                    f'<span class="keyword-pill missing">{kw}</span>'
                    for kw in missing
                )
                st.markdown(pills_html, unsafe_allow_html=True)
            else:
                st.write("Great — no major missing keywords!")

        st.divider()

        # Rewrite Suggestions
        suggestions = result.get("rewrite_suggestions", [])
        if suggestions:
            st.markdown('<div class="section-header">✍️ Rewrite Suggestions</div>', unsafe_allow_html=True)
            st.caption("These specific changes will improve your ATS score and make your resume stronger.")

            for i, tip in enumerate(suggestions, 1):
                with st.expander(f"Suggestion {i} — {tip.get('section', 'Resume')}"):
                    st.markdown("**Current text:**")
                    st.markdown(
                        f"> {tip.get('original', 'N/A')}",
                    )
                    st.markdown("**Improved version:**")
                    st.success(tip.get("improved", ""))
                    st.markdown("**Why this helps:**")
                    st.caption(tip.get("reason", ""))

        st.divider()

        # Raw resume text expander (for debugging / transparency)
        with st.expander("View extracted resume text (for debugging)"):
            st.text(resume_text[:3000] + ("..." if len(resume_text) > 3000 else ""))

    except ValueError as e:
        st.error(f"Configuration error: {str(e)}")
        st.info("Make sure your .env file exists with ANTHROPIC_API_KEY=your-key-here")

    except RuntimeError as e:
        st.error(f"PDF reading error: {str(e)}")
        st.info("Try a different PDF or copy-paste your resume text manually.")

    except Exception as e:
        st.error(f"Something went wrong: {str(e)}")
        st.info("Check your internet connection and API key, then try again.")
