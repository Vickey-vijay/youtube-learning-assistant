"""YouTube Learning Assistant: paste a YouTube link, get a summary and chat with the video."""
import json
import os
import re
import tempfile
import time

import numpy as np
import streamlit as st
import yt_dlp
from dotenv import load_dotenv
from google import genai

load_dotenv()
MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
EMBED_MODEL = os.getenv("GEMINI_EMBED_MODEL", "gemini-embedding-001")
CHUNK_WORDS = 250      # words per chunk
CHUNK_OVERLAP = 40     # words shared between neighbouring chunks
TOP_K = 5              # chunks sent to Gemini for each question
MAX_CHUNKS = 80        # keeps embedding requests under the free-tier per-minute limit
RAG_MIN_WORDS = 1500   # shorter transcripts are sent whole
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
            "subtitleslangs": ["en", "en-orig", "en-US", "en-GB"],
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


@st.cache_resource
def _client(api_key=None):
    key = api_key or API_KEY
    if not key:
        raise RuntimeError("Missing Gemini API key. Put GEMINI_API_KEY in the .env file.")
    return genai.Client(api_key=key)


def chunk_text(text: str, size: int = CHUNK_WORDS, overlap: int = CHUNK_OVERLAP) -> list:
    """Split the transcript into overlapping word windows."""
    words = text.split()
    step = max(size - overlap, 1)
    return [" ".join(words[i:i + size]) for i in range(0, max(len(words), 1), step)]


def embed(texts: list) -> np.ndarray:
    """Embed a list of texts with the Gemini embedding model (batched)."""
    vectors = []
    for i in range(0, len(texts), 90):
        res = with_retry(lambda: _client().models.embed_content(model=EMBED_MODEL, contents=texts[i:i + 90]))
        vectors += [e.values for e in res.embeddings]
    arr = np.array(vectors, dtype="float32")
    return arr / np.linalg.norm(arr, axis=1, keepdims=True)


def build_index(transcript: str) -> dict:
    """Chunk the transcript and embed the chunks. If the embedding service is unavailable
    (for example the free quota is used up) the index has no vectors and retrieve() falls back
    to keyword matching, so long videos still work."""
    step = max(CHUNK_WORDS - CHUNK_OVERLAP, -(-len(transcript.split()) // MAX_CHUNKS))  # ceil division
    chunks = chunk_text(transcript, step + CHUNK_OVERLAP)  # at most MAX_CHUNKS windows
    try:
        return {"chunks": chunks, "vectors": embed(chunks)}
    except Exception:
        return {"chunks": chunks, "vectors": None}


def retrieve(index: dict, question: str, k: int = TOP_K) -> str:
    """Return the k chunks most relevant to the question, in video order.
    Uses cosine similarity of embeddings, or keyword overlap when there are no vectors."""
    if index["vectors"] is not None:
        try:
            scores = index["vectors"] @ embed([question])[0]
        except Exception:
            scores = None
    else:
        scores = None
    if scores is None:
        words = {w for w in re.findall(r"[a-z0-9]+", question.lower()) if len(w) > 3}
        scores = np.array([len(words & set(re.findall(r"[a-z0-9]+", c.lower()))) for c in index["chunks"]])
    top = sorted(np.argsort(scores)[::-1][:k])
    return "\n\n".join(index["chunks"][i] for i in top)


def parse_json(text: str):
    """Gemini sometimes wraps JSON in code fences; strip them before parsing."""
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    return json.loads(text)


def make_quiz(transcript: str, n: int = 5) -> list:
    raw = ask_gemini(
        f"From this transcript create {n} multiple choice questions. Reply with JSON only: a list of "
        '{"question": str, "options": [4 strings], "answer": index 0-3, "explanation": str}.\n\n' + transcript)
    return parse_json(raw)


def make_flashcards(transcript: str, n: int = 8) -> list:
    raw = ask_gemini(
        f"From this transcript create {n} flashcards of key concepts. Reply with JSON only: a list of "
        '{"front": str, "back": str}.\n\n' + transcript)
    return parse_json(raw)


def with_retry(fn, tries: int = 5):
    """Retry on temporary Gemini errors (503 overload, 429 rate limit) with growing waits."""
    for attempt in range(tries):
        try:
            return fn()
        except Exception as exc:
            temporary = any(c in str(exc) for c in ("503", "429", "UNAVAILABLE", "RESOURCE_EXHAUSTED"))
            if not temporary or attempt == tries - 1:
                raise
            wait = 20 * (attempt + 1) if "429" in str(exc) else 2 ** (attempt + 1)
            time.sleep(wait)


def ask_gemini(prompt: str) -> str:
    return with_retry(lambda: _client().models.generate_content(model=MODEL, contents=prompt)).text.strip()


def summarize(transcript: str) -> str:
    return ask_gemini(
        "Here is a YouTube video transcript:\n\n" + transcript +
        "\n\nSummarize the content briefly, without missing any key points. Use bullet points."
    )


def answer(transcript: str, history: list, question: str, index: dict = None) -> str:
    context = retrieve(index, question) if index else transcript
    convo = "\n".join(f"{m['role']}: {m['content']}" for m in history[-10:])
    return ask_gemini(
        "You are a tutor helping a student learn from a YouTube video. Answer using the transcript; "
        "if the transcript does not cover it, say so, then help with general knowledge.\n\n"
        f"TRANSCRIPT:\n{transcript}\n\nCHAT SO FAR:\n{convo}\n\nSTUDENT QUESTION: {question}"
    )


def main():
    """Build the Streamlit page. Streamlit re-runs this whole function on every interaction."""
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
                        for k in ("summary", "quiz", "cards", "index"):
                            st.session_state.pop(k, None)
                        if len(st.session_state.transcript.split()) >= RAG_MIN_WORDS:
                            st.session_state.index = build_index(st.session_state.transcript)
                        st.session_state.messages = []
                        st.success("Transcript ready.")
                    except Exception as exc:
                        st.error(f"Could not get the transcript: {exc}")
        if "link" in st.session_state:
            st.video(st.session_state.link)

    if "transcript" not in st.session_state:
        st.info("Paste a YouTube link in the sidebar and press **Load video** to begin.")
        st.stop()

    tab_summary, tab_chat, tab_quiz, tab_cards = st.tabs(
        ["📄 Summary", "🧠 Chat with the video", "📝 Quiz", "🃏 Flashcards"])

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
                    reply = answer(st.session_state.transcript, st.session_state.messages, question,
                                   st.session_state.get("index"))
            except Exception as exc:
                reply = f"Gemini error: {exc}"
            st.chat_message("assistant").write(reply)
            st.session_state.messages += [
                {"role": "user", "content": question},
                {"role": "assistant", "content": reply},
            ]

    with tab_quiz:
        if st.button("Generate quiz"):
            with st.spinner("Writing questions..."):
                try:
                    st.session_state.quiz = make_quiz(st.session_state.transcript)
                except Exception as exc:
                    st.error(f"Could not create the quiz: {exc}")
        for i, q in enumerate(st.session_state.get("quiz", [])):
            st.markdown(f"**Q{i + 1}. {q['question']}**")
            pick = st.radio("Choose", q["options"], index=None, key=f"q{i}", label_visibility="collapsed")
            if pick is not None:
                if q["options"].index(pick) == q["answer"]:
                    st.success("Correct. " + q["explanation"])
                else:
                    st.error(f"Not quite. Answer: {q['options'][q['answer']]}. {q['explanation']}")

    with tab_cards:
        if st.button("Generate flashcards"):
            with st.spinner("Making cards..."):
                try:
                    st.session_state.cards = make_flashcards(st.session_state.transcript)
                except Exception as exc:
                    st.error(f"Could not create flashcards: {exc}")
        for c in st.session_state.get("cards", []):
            with st.expander(c["front"]):
                st.write(c["back"])


if __name__ == "__main__":
    main()
