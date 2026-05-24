import streamlit as st
import os
import sys

# ---------- Backend access ----------
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from backend.pdf_loader import extract_text_from_pdf
from backend.ocr_loader import extract_text_from_image
from backend.summarizer import summarize_judgement
from backend.chatbot import answer_question

# ---------- Page config ----------
st.set_page_config(
    page_title="Legal Judgement Analyzer",
    page_icon="⚖️",
    layout="centered"
)

# ---------- SESSION STATE ----------
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

# ---------- UI CSS ----------
st.markdown("""
<style>

/* Background */
.stApp {
    background: linear-gradient(135deg, #0f172a, #1e293b);
    font-family: 'Segoe UI', sans-serif;
}

/* Main container */
section.main > div {
    background: rgba(255, 255, 255, 0.05);
    backdrop-filter: blur(12px);
    padding: 40px;
    border-radius: 16px;
    max-width: 900px;
    margin: auto;
    box-shadow: 0px 10px 30px rgba(0,0,0,0.4);
}

/* Title */
h1 {
    color: #38bdf8;
    text-align: center;
    font-size: 40px;
    font-weight: 700;
}

/* Section headings (VERY IMPORTANT FIX) */
h2, h3, h4 {
    color: #f1f5f9 !important;
    font-weight: 600;
}

/* Subtitle */
.subtitle {
    text-align: center;
    color: #e2e8f0;
    font-size: 16px;
    margin-bottom: 30px;
}

/* Summary Box */
.summary-box {
    background: rgba(255,255,255,0.08);
    padding: 20px;
    border-left: 4px solid #38bdf8;
    border-radius: 10px;
    margin-top: 20px;
    color: #e2e8f0;
    font-size: 16px;
}

/* Buttons */
div.stButton > button {
    background: linear-gradient(135deg, #38bdf8, #0ea5e9);
    color: white;
    font-size: 16px;
    border-radius: 10px;
    padding: 12px;
    border: none;
    transition: 0.3s;
}

div.stButton > button:hover {
    transform: scale(1.03);
    box-shadow: 0px 6px 20px rgba(56,189,248,0.4);
}

/* Input box */
input {
    background-color: #0f172a !important;
    color: white !important;
    border-radius: 8px !important;
    border: 1px solid #334155 !important;
}

/* Radio */
div[role="radiogroup"] {
    color: white;
}

/* Labels (Upload Judgement, Language etc.) */
label {
    color: #e2e8f0 !important;
    font-weight: 500;
}

/* File uploader */
[data-testid="stFileUploader"] {
    color: white !important;
}

/* Uploaded file name */
[data-testid="stFileUploader"] span {
    color: #ffffff !important;
}

/* Success message */
[data-testid="stAlert"] {
    color: #ffffff !important;
}

/* Expander */
[data-testid="stExpander"] {
    color: #ffffff !important;
}

/* General text */
p, span, div {
    color: #e2e8f0 !important;
}

/* Footer */
.footer {
    text-align:center;
    color:#94a3b8;
    margin-top:40px;
}

</style>
""", unsafe_allow_html=True)

# ---------- HEADER ----------
st.markdown("<h1>⚖️ AI Legal Judgement Analyzer</h1>", unsafe_allow_html=True)
st.markdown("<div class='footer'>AI Project · Legal Judgement Summarization System</div>", unsafe_allow_html=True)

st.divider()

# ---------- LANGUAGE ----------
language = st.radio(
    "Language Preference",
    ["English", "Telugu"],
    horizontal=True
)

# ---------- FILE UPLOAD ----------
uploaded_file = st.file_uploader(
    "Upload Judgement (PDF / Image)",
    type=["pdf", "jpg", "jpeg", "png"]
)

extracted_text = ""

if uploaded_file:
    os.makedirs("data/uploads", exist_ok=True)
    file_path = os.path.join("data/uploads", uploaded_file.name)

    with open(file_path, "wb") as f:
        f.write(uploaded_file.read())

    st.success("Document uploaded successfully")

    with st.spinner("Reading document..."):
        if uploaded_file.type == "application/pdf":
            extracted_text = extract_text_from_pdf(file_path)
        else:
            extracted_text = extract_text_from_image(file_path)

    if extracted_text.strip():
        with st.expander("View extracted text (optional)"):
            st.text(extracted_text[:4000])

# ---------- SUMMARY ----------
if extracted_text.strip():
    st.markdown("### Final Judgement Summary")

    if st.button("Generate Summary"):
        with st.spinner("Analyzing judgement..."):
            summary = summarize_judgement(extracted_text, language)

        st.markdown(
            f"<div class='summary-box'>{summary}</div>",
            unsafe_allow_html=True
        )

    # ---------- CHATBOT ----------
    st.markdown("### 💬 Ask Questions from Judgement")

    # ✅ CLEAR CHAT BUTTON
    col1, col2 = st.columns([8, 1])
    with col2:
        if st.button("🗑️"):
            st.session_state.chat_history = []

    # ---------- CHAT FORM ----------
    with st.form("chat_form", clear_on_submit=True):
        user_question = st.text_input(
            "",
            placeholder="Ask a question from the judgement..."
        )
        submitted = st.form_submit_button("⬆️")

        if submitted and user_question.strip():
            answer = answer_question(extracted_text, user_question, language)

            st.session_state.chat_history.append(
                {"q": user_question, "a": answer}
            )

    # ---------- CHAT HISTORY ----------
    for chat in st.session_state.chat_history:
        st.markdown(
            f"""
            <div class="summary-box">
            <b>Question:</b> {chat['q']}<br><br>
            <b>Answer:</b> {chat['a']}
            </div>
            """,
            unsafe_allow_html=True
        )

# ---------- FOOTER ----------
st.markdown(
    "<div style='text-align:center;color:#64748b;font-size:14px;margin-top:40px;'>"
    "Academic Project · Legal Judgement Summarization & Q&A System"
    "</div>",
    unsafe_allow_html=True
)