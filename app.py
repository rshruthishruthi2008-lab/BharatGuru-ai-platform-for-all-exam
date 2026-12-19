import streamlit as st
from PIL import Image
import google.generativeai as genai

st.set_page_config(page_title="BharatGuru - One App All Exams", page_icon="🎓", layout="wide")
st.title("🎓 BharatGuru - One App, All Exams")
st.caption("School to UPSC to Engineering | Syllabus + PYQ + Marking Scheme")
st.caption("👩‍💻 Created by R Shruthi")

# API Key - from Streamlit Secrets
try:
    api_key = st.secrets["GOOGLE_API_KEY"]
except Exception:
    st.error("GOOGLE_API_KEY missing in Streamlit Secrets. Go to Manage app > Settings > Secrets and add it.")
    st.stop()

genai.configure(api_key=api_key)
# Model name can be overridden in Secrets (GEMINI_MODEL) if Google retires this one
MODEL_NAME = st.secrets.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
model = genai.GenerativeModel(MODEL_NAME)


def ask(prompt, image=None):
    """Call Gemini safely and return text."""
    try:
        res = model.generate_content([prompt, image] if image else prompt)
        return res.text
    except Exception as e:
        return f"⚠️ AI error: {e}"


all_exams = [
    "PUC I & II", "PUC I", "PUC II", "CBSE 11", "CBSE 12", "ICSE 11", "ICSE 12",
    "SSLC Karnataka", "SSLC CBSE", "Degree BCom", "Degree BBA", "Degree BCA",
    "Bangalore Univ", "VTU BTech",
    "UPSC CSE", "KPSC KAS", "KPSC FDA/SDA", "KPSC PSI/PC",
    "Railway RRB NTPC", "Railway Group D", "Banking IBPS PO", "Banking SBI PO",
    "SSC CGL", "SSC CHSL", "NDA", "CDS", "KCET", "JEE", "NEET"
]

langs = ["English", "Kannada", "Hinglish", "Hindi", "Telugu", "Tamil", "Malayalam",
         "Marathi", "Urdu", "Gujarati", "Bengali", "Punjabi"]

marking_schemes = {
    "PUC I & II": "PUC: 1M one sentence, 2M 2-3 points, 5M 10-12 points, 10M full answer with example",
    "PUC I": "PUC I: 1M one sentence, 2M 2-3 points, 5M 10-12 points, 10M full answer with example",
    "PUC II": "PUC II: 1M one sentence, 2M 2-3 points, 5M 10-12 points, 10M full answer with example",
    "CBSE 11": "CBSE 11: 1M objective, 2M 30-50 words, 3M 50-75 words, 5M 100-150 words",
    "CBSE 12": "CBSE 12: 1M objective, 3M 50-75 words, 6M 150-200 words",
    "ICSE 11": "ICSE 11: Section A compulsory short answers, Section B choice-based long answers; marks as per paper",
    "ICSE 12": "ICSE 12: Section A compulsory short answers, Section B choice-based long answers; marks as per paper",
    "SSLC Karnataka": "SSLC Karnataka: 625 marks total; 1M, 2M, 3M, 4M questions as per KSEAB blueprint",
    "SSLC CBSE": "CBSE Class 10: 1M objective, 2M, 3M, 5M with internal choice; 80 theory + 20 internal",
    "Degree BCom": "BCom (Univ.): 2M short, 5M medium, 10M long answers; typically 70 theory + 30 internal",
    "Degree BBA": "BBA (Univ.): 2M short, 5M medium, 10M long answers; typically 70 theory + 30 internal",
    "Degree BCA": "BCA (Univ.): 2M short, 5M medium, 10M long answers; typically 70 theory + 30 internal",
    "Bangalore Univ": "Bangalore Univ: 2M, 5M, 10M pattern; 60-70 theory + internal assessment",
    "VTU BTech": "VTU: 100M paper (50M scaled), Part A/B modules with internal choice; CIE 50 + SEE 50",
    "UPSC CSE": "UPSC Mains: 10M 150 words, 15M 250 words Intro-Body-Conclusion. Prelims: 2M MCQ, -0.66 negative",
    "KPSC KAS": "KPSC KAS: Prelims 2M MCQ, 0.5 negative. Mains 250M per paper",
    "KPSC FDA/SDA": "KPSC FDA/SDA: Objective MCQs, 1M each, 0.25 negative (check latest notification)",
    "KPSC PSI/PC": "KPSC PSI/PC: Objective + descriptive papers, negative marking as per notification",
    "Railway RRB NTPC": "RRB NTPC: 1M per Q, 1/3 negative in Stage 2",
    "Railway Group D": "RRB Group D: 1M per Q, 1/3 negative, 100 Qs in CBT",
    "Banking IBPS PO": "IBPS PO: 1M per Q, 0.25 negative",
    "Banking SBI PO": "SBI PO: 1M per Q, 0.25 negative; Mains has descriptive paper of 50M",
    "SSC CGL": "SSC CGL: 2M per Q, 0.5 negative",
    "SSC CHSL": "SSC CHSL: 2M per Q, 0.5 negative",
    "NDA": "NDA: Maths 2.5M per Q, GAT 4M per Q, negative marking applies",
    "CDS": "CDS: 1M per Q (English/GK/Maths), 1/3 negative",
    "KCET": "KCET: 1M per Q, no negative",
    "JEE": "JEE Main: 4M per Q, -1 negative (numerical: no negative in some sections)",
    "NEET": "NEET: 4M per Q, -1 negative",
}

# Typical paper pattern text (used as a quick reference; AI expands it)
exam_patterns = {
    "UPSC CSE": "Prelims: GS-I + CSAT (CSAT qualifying 33%). Mains: 9 papers (Essay, GS I-IV, Optional x2, Language qualifying). Interview: 275M.",
    "JEE": "Physics, Chemistry, Maths. 75 Qs, 300M, 3 hours. MCQ + numerical.",
    "NEET": "Physics, Chemistry, Biology. 180 Qs, 720M, 3h 20m.",
    "KCET": "Physics, Chemistry, Maths/Biology. 60 Qs each, 1 hour 20 min per subject.",
    "NDA": "Maths 300M (2h30) + GAT 600M (2h30). SSB interview 900M.",
}

col1, col2 = st.columns(2)
with col1:
    exam = st.selectbox("📚 Exam", all_exams)
    subject = st.selectbox("Subject", [
        "Computer Science", "Accountancy", "Business Studies", "Economics", "Polity",
        "History", "Geography", "Maths", "Physics", "Chemistry", "Biology",
        "Reasoning", "General Studies", "Current Affairs"])
with col2:
    language = st.selectbox("🌐 Language", langs)
    syllabus = st.selectbox("📖 Syllabus", [
        "New 2025-26", "Old 2024-25", "UPSC Pattern", "KPSC Pattern", "RRB Pattern", "IBPS Pattern"])

board = st.selectbox("Board / Commission", [
    "Karnataka State", "CBSE", "ICSE", "UPSC", "KPSC", "Railway Board", "IBPS/SBI", "SSC", "VTU"])

current_marking = marking_schemes.get(exam, "As per board pattern - 1M, 2M, 5M, 10M")
st.info(f"📌 **Marking Scheme for {exam}:** {current_marking}")

tab1, tab2, tab3, tab4 = st.tabs(["🤖 AI Mentor", "📖 Syllabus", "📝 Paper Pattern", "🗂️ PYQ Practice"])

# ---------- AI Mentor ----------
with tab1:
    question = st.text_area("Ask your doubt", placeholder="Type your question here...")
    uploaded = st.file_uploader("Or upload a photo of the question", type=["png", "jpg", "jpeg"])
    img = Image.open(uploaded) if uploaded else None
    if img:
        st.image(img, width=300)
    if st.button("Get Answer"):
        if not question and not img:
            st.warning("Type a question or upload an image.")
        else:
            prompt = (
                f"You are an expert mentor for {exam} ({board}), subject {subject}, syllabus {syllabus}. "
                f"Answer in {language}. Follow this marking scheme: {current_marking}. "
                f"Match answer length and structure to the marks asked. If marks are not mentioned, "
                f"give a clear answer and suggest how to write it for full marks.\n\nQuestion: {question}"
            )
            with st.spinner("Thinking..."):
                st.markdown(ask(prompt, img))

# ---------- Syllabus ----------
with tab2:
    if st.button("Show Syllabus"):
        with st.spinner("Loading syllabus..."):
            st.markdown(ask(
                f"Give chapter-wise syllabus for {exam} {subject} {syllabus} in {language}. Simple bullet points."))

# ---------- Paper Pattern ----------
with tab3:
    st.markdown(f"**Exam:** {exam}\n\n**Marking Scheme:** {current_marking}")
    if exam in exam_patterns:
        st.markdown(f"**Pattern:** {exam_patterns[exam]}")
    if st.button("Show Full Paper Pattern"):
        with st.spinner("Loading paper pattern..."):
            st.markdown(ask(
                f"Explain the full paper pattern of {exam} for {subject} in {language}: number of papers, "
                f"sections, questions, marks, duration, negative marking and passing criteria. "
                f"Marking scheme reference: {current_marking}. Use a table where helpful. "
                f"Say if anything may have changed and should be checked on the official website."))

# ---------- PYQ Practice ----------
with tab4:
    st.markdown("Practice questions in the style of **previous year papers** for your selected exam.")
    c1, c2, c3 = st.columns(3)
    with c1:
        year = st.selectbox("Paper year style", ["2025", "2024", "2023", "2022", "2021", "2020", "Mixed"])
    with c2:
        num_q = st.slider("Number of questions", 3, 20, 5)
    with c3:
        show_answers = st.checkbox("Include answers & marking", value=True)
    topic = st.text_input("Specific chapter/topic (optional)")

    if st.button("Generate PYQ Practice Set"):
        with st.spinner("Preparing questions..."):
            prompt = (
                f"Create {num_q} previous-year-style questions for {exam} ({board}), subject {subject}, "
                f"syllabus {syllabus}, in the style of the {year} papers"
                f"{', topic: ' + topic if topic else ''}. Write in {language}. "
                f"Follow this marking scheme: {current_marking}. Mention marks for each question. "
                f"{'After the questions, give model answers and how marks are awarded (step marking / negative marking where applicable).' if show_answers else 'Do not give answers.'} "
                f"Mark them clearly as practice questions modelled on past papers, not verbatim copies.")
            st.markdown(ask(prompt))
    st.caption("⚠️ AI-generated practice questions. Verify real PYQs on the official board/commission website.")

