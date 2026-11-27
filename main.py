import os
import tempfile
import traceback
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from utils.audio_processor import process_input
from core.transcriber import transcribe_all
from core.summarize import summarize, generate_title
from core.extractor import (
    extract_action_items,
    extract_key_decisions,
    extract_questions,
)
from core.rag_engine import build_rag_chain, ask_question

load_dotenv()

st.set_page_config(
    page_title="AI Meeting Assistant",
    page_icon="🎙️",
    layout="wide",
)

# ---------------------------------------------------------------- helpers

def as_text(value) -> str:
    """Normalise LLM output (str / list / None) into markdown text."""
    if value is None:
        return "_Nothing found._"
    if isinstance(value, (list, tuple)):
        return "\n".join(f"- {item}" for item in value) or "_Nothing found._"
    text = str(value).strip()
    return text or "_Nothing found._"


def build_report(result: dict) -> str:
    return (
        f"# {result['title']}\n"
        f"_Generated {datetime.now():%Y-%m-%d %H:%M}_\n\n"
        f"## Summary\n{as_text(result['summary'])}\n\n"
        f"## Action Items\n{as_text(result['action_items'])}\n\n"
        f"## Key Decisions\n{as_text(result['key_decisions'])}\n\n"
        f"## Open Questions\n{as_text(result['open_questions'])}\n\n"
        f"## Full Transcript\n{result['transcript']}\n"
    )


def run_pipeline(source: str, language: str, status) -> dict:
    """Same steps as the CLI pipeline, but reports progress to the UI."""
    status.update(label="Processing audio…")
    chunks = process_input(source)

    status.update(label="Transcribing (this can take a while)…")
    transcript = transcribe_all(chunks, language=language)

    status.update(label="Generating title & summary…")
    title = generate_title(transcript)
    summary = summarize(transcript)

    status.update(label="Extracting action items, decisions & questions…")
    action_items = extract_action_items(transcript)
    decisions = extract_key_decisions(transcript)
    questions = extract_questions(transcript)

    status.update(label="Building chat index…")
    rag_chain = build_rag_chain(transcript)

    return {
        "title": title,
        "transcript": transcript,
        "summary": summary,
        "action_items": action_items,
        "key_decisions": decisions,
        "open_questions": questions,
        "rag_chain": rag_chain,
    }


def reset_state():
    for key in ("result", "messages"):
        st.session_state.pop(key, None)


# ---------------------------------------------------------------- state

st.session_state.setdefault("result", None)
st.session_state.setdefault("messages", [])

# ---------------------------------------------------------------- sidebar

with st.sidebar:
    st.title("🎙️ Meeting Assistant")
    st.caption("Transcribe, summarize and chat with your meetings.")
    st.divider()

    source_type = st.radio("Input type", ["YouTube URL", "Upload file"], horizontal=True)

    youtube_url, uploaded = "", None
    if source_type == "YouTube URL":
        youtube_url = st.text_input(
            "YouTube URL", placeholder="https://www.youtube.com/watch?v=..."
        ).strip()
    else:
        uploaded = st.file_uploader(
            "Audio / video file",
            type=["mp3", "wav", "m4a", "mp4", "mkv", "webm", "ogg", "flac", "mov"],
        )

    language = st.selectbox("Language", ["english", "hinglish"])

    can_run = bool(youtube_url) if source_type == "YouTube URL" else uploaded is not None
    run_clicked = st.button(
        "🚀 Analyze", type="primary", use_container_width=True, disabled=not can_run
    )

    if st.session_state.result:
        st.button("🗑️ Clear results", on_click=reset_state, use_container_width=True)

# ---------------------------------------------------------------- run pipeline

if run_clicked:
    reset_state()
    tmp_path = None
    try:
        if source_type == "Upload file":
            suffix = os.path.splitext(uploaded.name)[1]
            with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
                tmp.write(uploaded.getbuffer())
                tmp_path = tmp.name
            source = tmp_path
        else:
            source = youtube_url

        with st.status("Starting…", expanded=True) as status:
            st.session_state.result = run_pipeline(source, language, status)
            status.update(label="Done!", state="complete", expanded=False)
        st.session_state.messages = []
    except Exception as e:
        st.error(f"Something went wrong: {e}")
        with st.expander("Technical details"):
            st.code(traceback.format_exc())
    finally:
        if tmp_path and os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

# ---------------------------------------------------------------- main view

result = st.session_state.result

if not result:
    st.title("AI Meeting Assistant")
    st.info(
        "Paste a YouTube URL or upload a recording in the sidebar, then click **Analyze**."
    )
    st.stop()

st.title(f"📌 {result['title']}")

st.download_button(
    "⬇️ Download report (.md)",
    data=build_report(result),
    file_name="meeting_report.md",
    mime="text/markdown",
)

tab_summary, tab_actions, tab_decisions, tab_questions, tab_transcript = st.tabs(
    ["📋 Summary", "✅ Action Items", "🔑 Key Decisions", "❓ Open Questions", "📝 Transcript"]
)

with tab_summary:
    st.markdown(as_text(result["summary"]))
with tab_actions:
    st.markdown(as_text(result["action_items"]))
with tab_decisions:
    st.markdown(as_text(result["key_decisions"]))
with tab_questions:
    st.markdown(as_text(result["open_questions"]))
with tab_transcript:
    st.text_area(
        "Full transcript",
        value=result["transcript"],
        height=400,
        label_visibility="collapsed",
    )

# ---------------------------------------------------------------- chat

st.divider()
st.subheader("💬 Chat with your meeting")

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if question := st.chat_input("Ask something about the meeting…"):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Thinking…"):
            try:
                answer = str(ask_question(result["rag_chain"], question))
            except Exception as e:
                answer = f"⚠️ Sorry, I couldn't answer that: {e}"
        st.markdown(answer)
    st.session_state.messages.append({"role": "assistant", "content": answer})