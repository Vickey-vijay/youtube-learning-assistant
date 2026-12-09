"""Tests for the YouTube Learning Assistant.
Run from the project folder:  python tests/run_tests.py
Part 1: unit tests (no network). Part 2: live tests (need internet and GEMINI_API_KEY).
Results are written to docs/test_results.json."""
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import app  # noqa: E402

results = {"unit": [], "live": []}


def check(name, cond):
    results["unit"].append({"test": name, "passed": bool(cond)})
    print(("PASS " if cond else "FAIL ") + name)


# ---- Part 1: unit tests
vtt = "WEBVTT\nKind: captions\n\n00:00:00.000 --> 00:00:02.000\nhello <c>world</c>\n\n00:00:02.000 --> 00:00:04.000\nhello world\n\n00:00:04.000 --> 00:00:06.000\nsecond line\n"
check("vtt_to_text removes headers, timestamps and tags", app.vtt_to_text(vtt) == "hello world second line")
check("vtt_to_text drops repeated caption lines", app.vtt_to_text(vtt).count("hello world") == 1)
check("vtt_to_text on empty input gives empty string", app.vtt_to_text("") == "")
words = " ".join(f"w{i}" for i in range(1000))
ch = app.chunk_text(words, size=250, overlap=40)
check("chunk_text makes overlapping chunks", len(ch) == 5 and ch[0].split()[-40:] == ch[1].split()[:40])
check("chunk_text keeps every word", set(words.split()) <= set(" ".join(ch).split()))
check("chunk_text on short text gives one chunk", len(app.chunk_text("a b c")) == 1)
check("parse_json strips code fences", app.parse_json('```json\n[{"a": 1}]\n```') == [{"a": 1}])
check("parse_json reads plain JSON", app.parse_json('[1, 2]') == [1, 2])

# ---- Part 2: live tests
if os.getenv("GEMINI_API_KEY") or os.getenv("genai_apikey") or os.getenv("Gemini_API"):
    app.API_KEY = app.API_KEY or os.getenv("Gemini_API")
    videos = [
        ("Short lecture (3 min)", "https://youtu.be/Cu3R5it4cQs"),
        ("Medium talk (19 min)", "https://www.youtube.com/watch?v=iG9CE55wbtY"),
        ("Long lecture (CS50, ~2 h)", "https://www.youtube.com/watch?v=3LPJfIKxwWc"),
        ("Invalid link", "https://www.youtube.com/watch?v=aaaaaaaaaaa"),
    ]
    for label, url in videos:
        row = {"case": label, "url": url}
        time.sleep(20)  # be polite to YouTube and the API rate limits
        t0 = time.time()
        try:
            text = app.get_transcript(url)
            row["transcript_seconds"] = round(time.time() - t0, 1)
            row["words"] = len(text.split())
            t1 = time.time()
            if row["words"] >= app.RAG_MIN_WORDS:
                idx = app.build_index(text)
                row["chunks"] = len(idx["chunks"])
                row["index_seconds"] = round(time.time() - t1, 1)
            else:
                idx = None
                row["chunks"] = 1
            t2 = time.time()
            reply = app.answer(text, [], "What are the main topics of this video?", idx)
            row["answer_seconds"] = round(time.time() - t2, 1)
            row["answer_words"] = len(reply.split())
            row["status"] = "OK"
        except Exception as exc:
            row["status"] = "Error handled"
            row["error"] = str(exc)[:120]
        results["live"].append(row)
        print(row)
os.makedirs("docs", exist_ok=True)
json.dump(results, open("docs/test_results.json", "w"), indent=2)
print("unit passed:", sum(r["passed"] for r in results["unit"]), "/", len(results["unit"]))
