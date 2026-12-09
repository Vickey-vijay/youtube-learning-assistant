"""YouTube Learning Assistant: paste a YouTube link, get a summary and chat with the video."""
import os
import re
import tempfile

import streamlit as st
import yt_dlp
from dotenv import load_dotenv
from google import genai

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
API_KEY = os.getenv("GEMINI_API_KEY") or os.getenv("genai_apikey")

st.set_page_config(page_title="Learn Assistant", layout="wide", page_icon="🎯")


def vtt_to_text(vtt: str) -> str:
    """Strip WEBVTT headers, timestamps and tags; drop the repeated lines of auto-captions."""
    lines, last = [], ""
    for raw in vtt.splitlines():
        line = raw.strip()
        if not line or line.startswith(("WEBVTT", "Kind:", "Language:", "NOTE")) or "-->" in line:
            continue
        line = re.sub(r"<[^>]+>", "", line).strip()
        if line and line != last:
            lines.append(line)
            last = line
    return " ".join(lines)


def get_transcript(link: str) -> str:
    """Download English subtitles (manual or auto-generated) with yt-dlp and return plain text."""
    with tempfile.TemporaryDirectory() as tmp:
        opts = {
            "quiet": True,
            "skip_download": True,
            "writesubtitles": True,
            "writeautomaticsub": True,
            "subtitleslangs": ["en.*", "en"],
            "subtitlesformat": "vtt",
            "outtmpl": os.path.join(tmp, "video.%(ext)s"),
        }
        with yt_dlp.YoutubeDL(opts) as ydl:
            ydl.download([link])
        files = [f for f in os.listdir(tmp) if f.endswith(".vtt")]
        if not files:
            raise RuntimeError("No English subtitles are available for this video.")
        with open(os.path.join(tmp, files[0]), encoding="utf-8") as f:
            return vtt_to_text(f.read())


def ask_gemini(prompt: str) -> str:
    if not API_KEY:
        raise RuntimeError("Missing Gemini API key. Put GEMINI_API_KEY in the .env file.")
    client = genai.Client(api_key=API_KEY)
    return client.models.generate_content(model=MODEL, contents=prompt).text.strip()


def summarize(transcript: str) -> str:
    return ask_gemini(
        "Here is a YouTube video transcript:\n\n" + transcript +
        "\n\nSummarize the content briefly, without missing any key points. Use bullet points."
    )


def answer(transcript: str, history: list, question: str) -> str:
    convo = "\n".join(f"{m['role']}: {m['content']}" for m in history[-10:])
    return ask_gemini(
        "You are a tutor helping a student learn from a YouTube video. Answer using the transcript; "
        "if the transcript does not cover it, say so, then help with general knowledge.\n\n"
        f"TRANSCRIPT:\n{transcript}\n\nCHAT SO FAR:\n{convo}\n\nSTUDENT QUESTION: {question}"
    )


st.title("🎯 Learn from any YouTube video")
st.caption("Paste a link, get a summary, then chat with the video.")

with st.sidebar:
    st.header("YouTube link")
    link = st.text_input("Paste the video link", placeholder="https://youtu.be/...")
    if st.button("Load video", type="primary", use_container_width=True):
        if not re.search(r"(youtube\.com|youtu\.be)", link or ""):
            st.error("Please paste a valid YouTube link.")
        else:
            with st.spinner("Getting transcript..."):
                try:
                    st.session_state.transcript = get_transcript(link)
                    st.session_state.link = link
                    st.session_state.pop("summary", None)
                    st.session_state.messages = []
                    st.success("Transcript ready.")
                except Exception as exc:
                    st.error(f"Could not get the transcript: {exc}")
    if "link" in st.session_state:
        st.video(st.session_state.link)

if "transcript" not in st.session_state:
    st.info("Paste a YouTube link in the sidebar and press **Load video** to begin.")
    st.stop()

tab_summary, tab_chat = st.tabs(["📄 Summary", "🧠 Chat with the video"])

with tab_summary:
    if "summary" not in st.session_state:
        with st.spinner("Summarizing..."):
            try:
                st.session_state.summary = summarize(st.session_state.transcript)
            except Exception as exc:
                st.error(f"Gemini error: {exc}")
    st.markdown(st.session_state.get("summary", ""))
    with st.expander("Full transcript"):
        st.write(st.session_state.transcript)

with tab_chat:
    st.session_state.setdefault("messages", [])
    for m in st.session_state.messages:
        st.chat_message(m["role"]).write(m["content"])
    if question := st.chat_input("Ask anything about the video"):
        st.chat_message("user").write(question)
        try:
            with st.spinner("Thinking..."):
                reply = answer(st.session_state.transcript, st.session_state.messages, question)
        except Exception as exc:
            reply = f"Gemini error: {exc}"
        st.chat_message("assistant").write(reply)
        st.session_state.messages += [
            {"role": "user", "content": question},
            {"role": "assistant", "content": reply},
        ]
