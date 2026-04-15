import streamlit as st
import tempfile
import time
import os
import sys

# Fix import path - Make sure Python can find 'backend' folder
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
sys.path.insert(0, parent_dir)

# Updated imports
from backend.transcriber import transcribe_and_analyze
from backend.summarizer import summarize_text
from backend.topics import extract_topics
from backend.qa import create_vector_db, ask_question
from backend.meeting_insights import generate_meeting_insights
from backend.pdf_export import create_pdf

# Rest of your code remains exactly the same...
# ---------------- PAGE CONFIG ----------------
st.set_page_config(
    page_title="AI Transcribing Bot",
    page_icon="🎙️",
    layout="wide"
)
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

# ---------------- SESSION STATE ----------------
for key in ["speaker_transcript", "transcript", "summary", "topics",
            "full_text", "language", "segments", "insights"]:
    if key not in st.session_state:
        st.session_state[key] = "" if key != "topics" else []

# ---------------- GLOBAL STYLE ----------------
st.markdown("""
<style>
body { background-color: #0e1117; }
.hero {
    padding: 40px;
    border-radius: 20px;
    background: linear-gradient(135deg,#00c6ff,#0072ff);
    color: white;
    text-align: center;
    margin-bottom: 30px;
}
.hero h1 { font-size: 60px; font-weight: 800; }
.hero p { font-size: 20px; opacity: 0.9; }
.stTabs [data-baseweb="tab"] {
    font-size: 16px;
}
</style>
""", unsafe_allow_html=True)

# ---------------- HEADER ----------------
st.markdown("""
<div class="hero">
<h1>🎙️ AI Transcribing Bot</h1>
<p>Upload audio → Transcript → Summary → Topics → Insights → Chat</p>
</div>
""", unsafe_allow_html=True)

# ---------------- SIDEBAR ----------------
st.sidebar.title("⚙️ Settings")
show_summary = st.sidebar.checkbox("Generate Summary", True)
show_topics = st.sidebar.checkbox("Extract Topics", True)
enable_chat = st.sidebar.checkbox("Enable Chat with Transcript", True)
st.sidebar.markdown("---")
st.sidebar.info("Built with Whisper + Transformers + NLP")

# ---------------- FILE UPLOAD ----------------
st.markdown("### 📂 Upload Audio File")
uploaded_file = st.file_uploader(
    "Upload audio",
    type=["mp3", "wav", "m4a"]
)

# ---------------- PROCESS AUDIO ----------------
if uploaded_file:
    st.audio(uploaded_file)
    with tempfile.NamedTemporaryFile(delete=False) as tmp:
        tmp.write(uploaded_file.read())
        audio_path = tmp.name

    if st.button("🚀 Process Audio"):
        start_time = time.time()
        progress = st.progress(0)

        # -------- TRANSCRIPTION --------
        with st.spinner("🎧 Transcribing audio..."):
            result = transcribe_and_analyze(audio_path)

        transcript = result.get("transcript", "").strip()
        language = result.get("language", "en")

        progress.progress(20)

        # -------- SUMMARY --------
        if show_summary:
            with st.spinner("🧠 Generating summary..."):
                summary = summarize_text(transcript)
        else:
            summary = "Summary disabled"

        progress.progress(50)

        # -------- TOPICS --------
        if show_topics:
            with st.spinner("📊 Extracting topics..."):
                topics = extract_topics(transcript)
        else:
            topics = []

        progress.progress(70)

        # -------- INSIGHTS --------
        with st.spinner("📌 Generating meeting insights..."):
            insights = generate_meeting_insights(transcript)

        progress.progress(85)

        # -------- VECTOR DB --------
        if enable_chat:
            index, sentences = create_vector_db(transcript)
            st.session_state.index = index
            st.session_state.sentences = sentences

        # -------- SAVE TO SESSION STATE --------
        st.session_state.transcript = transcript
        st.session_state.summary = summary
        st.session_state.topics = topics
        st.session_state.full_text = transcript
        st.session_state.language = language
        st.session_state.insights = insights

        progress.progress(100)
        st.success(f"✅ Completed in {round(time.time()-start_time,2)} sec")

# ---------------- DISPLAY RESULTS ----------------
if st.session_state.transcript:
    transcript = st.session_state.transcript
    summary = st.session_state.summary
    topics = st.session_state.topics
    insights = st.session_state.insights

    st.markdown("---")
    st.info(f"🌐 Language: {st.session_state.language}")

    # -------- METRICS --------
    c1, c2, c3 = st.columns(3)
    c1.metric("Word Count", len(transcript.split()))
    c2.metric("Characters", len(transcript))
    c3.metric("Segments", len(st.session_state.get("segments", [])))

    st.markdown("---")

    # -------- TABS --------
    tabs = ["📜 Transcript", "🧠 Summary", "📊 Topics", "📌 Insights"]
    if enable_chat:
        tabs.append("💬 Chat")
    tab_objects = st.tabs(tabs)

    with tab_objects[0]:
        st.markdown("### Transcript")
        st.code(transcript, language="markdown")
        st.download_button("Download", transcript, "transcript.txt")

    with tab_objects[1]:
        st.markdown("### Summary")
        st.write(summary)
        st.download_button("Download Summary", summary, "summary.txt")

    with tab_objects[2]:
        st.markdown("### Key Topics")
        for i, topic in enumerate(topics, 1):
            st.markdown(f"**{i}. {topic}**")

    with tab_objects[3]:
        st.markdown("### AI Meeting Insights")
        st.write(insights)

    # -------- CHAT --------
    if enable_chat and len(tabs) > 4:
        with tab_objects[4]:
            st.markdown("### Ask Questions")
            question = st.chat_input("Ask something...")
            if question:
                st.chat_message("user").write(question)
                with st.spinner("Thinking..."):
                    answer = ask_question(
                        question,
                        st.session_state.index,
                        st.session_state.sentences,
                        top_k=5
                    )
                st.chat_message("assistant").write(answer)

# -------- REPORT EXPORT --------
if st.session_state.transcript:
    if st.button("📄 Generate Professional PDF Report"):
        create_pdf(
            transcript=transcript,
            summary=summary,
            insights=insights,
            topics=topics,
            filename="AI_Meeting_Report.txt"
        )
        with open("AI_Meeting_Report.pdf", "rb") as f:
            st.download_button(
                label="⬇️ Download PDF Report",
                data=f,
                file_name="AI_Meeting_Report.txt",
                mime="text/plain"
            )