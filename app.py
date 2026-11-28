import streamlit as st
from google import genai
from google.genai import types
import wave, tempfile, os
import speech_recognition as sr
from PIL import Image
import fitz

# ---------- PAGE ----------
st.set_page_config(page_title="BharatGuru - AI PLATFORM FOR ALL EXAMS", page_icon="🎓", layout="wide")
st.title("🎓 BharatGuru - AI PLATFORM FOR ALL EXAMS")
st.caption("R.SHRUTHI | Cambridge Institute of Technology North Campus | Free 24x7 Guru")

# ---------- API KEY ----------
st.sidebar.header("🔑 Setup")
api_key = st.sidebar.text_input("Paste Gemini API Key", type="password")
if not api_key:
    st.warning("👈 Paste Gemini API Key in left sidebar to start")
    st.info("Get FREE key from: https://aistudio.google.com/app/apikey")
    st.stop()
client = genai.Client(api_key=api_key)

def save_wav(filename, pcm_data):
    with wave.open(filename, "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(24000)
        wf.writeframes(pcm_data)

# ---------- SELECTIONS ----------
col1, col2 = st.columns([2, 1])
with col2:
    st.markdown("### ⚙️ Select Your Details")
    board = st.selectbox("🏫 BOARD", ["Karnataka State Board", "CBSE", "ICSE", "State Board", "NEET / JEE Board", "UPSC / KPSC Board"])
    exam = st.selectbox("📚 EXAM", ["Karnataka SSLC", "Karnataka 1st PUC", "Karnataka 2nd PUC", "CBSE Class 10", "CBSE Class 12", "ICSE Class 10", "ICSE Class 12", "NEET", "JEE Main", "JEE Advanced", "KCET", "COMEDK", "UPSC", "KPSC", "SSC", "Banking", "General Knowledge"])
    subj = st.selectbox("📖 SUBJECT", ["Science", "Physics", "Chemistry", "Biology", "Maths", "Social Science", "History", "Geography", "Kannada", "English", "Computer Science", "All Subjects"])
    lang = st.selectbox("🌐 LANGUAGE", ["Kannada (ಕನ್ನಡ)", "English", "Hindi (हिन्दी)", "Tamil", "Telugu", "Malayalam", "Kanglish (Kannada+English)", "Hinglish"])
    voice_style = st.selectbox("🗣️ GOOGLE CLEAR VOICE", ["Kore (Female - Clearest)", "Puck (Male - Clear)", "Charon (Deep Male)", "Zephyr (Soft Female)"])
    mode = st.radio("Ask By", ["Text / Voice", "Photo", "PDF"], horizontal=True)

voice_map = {"Kore (Female - Clearest)": "Kore", "Puck (Male - Clear)": "Puck", "Charon (Deep Male)": "Charon", "Zephyr (Soft Female)": "Zephyr"}

# ---------- INPUT ----------
with col1:
    typed_q = ""; uploaded_text = ""; q = ""
    if mode == "Text / Voice":
        st.markdown("### 🎤 Speak (Kannada / English)")
        audio_input = st.audio_input("Click and speak your doubt")
        if audio_input:
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
                f.write(audio_input.getvalue()); path = f.name
            try:
                r = sr.Recognizer()
                with sr.AudioFile(path) as src: aud = r.record(src)
                try: typed_q = r.recognize_google(aud, language="kn-IN")
                except: typed_q = r.recognize_google(aud, language="en-IN")
                st.success(f"🎤 You said: {typed_q}")
            except: st.warning("Couldn't catch, please type")
            os.remove(path)
        q = st.text_area("Your Doubt", value=typed_q, height=140, placeholder="Ex: What is Photosynthesis? Explain in Kannada")
    elif mode == "Photo":
        photo = st.file_uploader("Upload Question Photo", type=["jpg", "png", "jpeg"])
        q = st.text_area("Add instruction", placeholder="Ex: Solve this sum step by step", height=80)
        if photo: st.image(photo, width=300)
    else:
        pdf = st.file_uploader("Upload PDF / Notes", type=["pdf"])
        q = st.text_area("What to do with PDF?", placeholder="Ex: Summarize this PDF in Kannada", height=80)
        if pdf:
            doc = fitz.open(stream=pdf.read(), filetype="pdf")
            uploaded_text = ""
            for page in doc: uploaded_text += page.get_text() + "\n"
            st.success(f"PDF loaded - {len(doc)} pages")

# ---------- ANSWER ----------
if st.button("GET ANSWER WITH GOOGLE VOICE 🔊", type="primary", use_container_width=True):
    if not q and mode != "PDF":
        st.warning("Speak or type first!")
    else:
        with st.spinner(f"Generating answer in {lang}..."):
            if mode == "PDF":
                prompt = f"You are BharatGuru for Board:{board} Exam:{exam} Subject:{subj}. Answer in {lang} in 5 points + example + textbook ref. Keep within 120 words. Question: {q} PDF: {uploaded_text[:4000]}"
            else:
                prompt = f"You are BharatGuru for Board:{board} Exam:{exam} Subject:{subj}. Answer in {lang} in 5 points + example + textbook ref. Keep within 100 words. Question: {q}"
            try:
                res = client.models.generate_content(model="gemini-3.8-flash", contents=prompt)
                answer = res.text
                st.success(answer)
                tts = client.models.generate_content(model="gemini-2.5-flash-preview-tts", contents=answer, config=types.GenerateContentConfig(response_modalities=["AUDIO"], speech_config=types.SpeechConfig(voice_config=types.VoiceConfig(prebuilt_voice_config=types.PrebuiltVoiceConfig(voice_name=voice_map[voice_style])))))
                pcm = tts.candidates[0].content.parts[0].inline_data.data
                with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as tmp:
                    save_wav(tmp.name, pcm); st.audio(tmp.name, autoplay=True)
                st.caption(f"🔊 {voice_style} | {board} | {exam} | {lang}")
            except Exception as e:
                st.error(f"Error: {e} - Check API Key in sidebar")

st.divider()
st.caption("✅ Board + Exam + Language + Voice  | founder - R.SHRUTHI | CAMBRIDEGE INSTITUTE OF TECHNOLOGY NORTH CAMPUS, BANGLORE |")