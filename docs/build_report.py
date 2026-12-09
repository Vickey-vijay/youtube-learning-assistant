"""Builds docs/YouTube_Learning_Assistant_Report.docx. Run: python docs/build_report.py"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from engine import Report  # noqa: E402
import content1 as c1  # noqa: E402
import content2 as c2  # noqa: E402
import content3 as c3  # noqa: E402

ROOT = os.path.join(HERE, "..")


def read(rel):
    return open(os.path.join(ROOT, rel), encoding="utf-8").read()


def appendices(r):
    r.h1("Appendix A: Complete Source Code (app.py)")
    r.p("The listing below is the complete, unmodified source of `app.py` at the time of writing. The newest version is always in the GitHub repository.")
    r.code(read("app.py"), 7.5)

    r.h1("Appendix B: Set-up Files")
    for name in ("requirements.txt", ".env.example", "setup.bat", "run.bat", ".gitignore"):
        r.h3(name)
        r.code(read(name))

    r.h1("Appendix C: Prompts Used")
    r.p("The prompts are reproduced in plain text. Text in capital letters or braces is replaced by the program at run time.")
    r.h3("C.1 Summary prompt")
    r.code("Here is a YouTube video transcript:\n\n{transcript}\n\nSummarize the content briefly, without missing any key points. Use bullet points.")
    r.h3("C.2 Chat prompt")
    r.code("You are a tutor helping a student learn from a YouTube video. Answer using the transcript;\nif the transcript does not cover it, say so, then help with general knowledge.\n\nTRANSCRIPT EXCERPTS:\n{five retrieved chunks, or the whole transcript for short videos}\n\nCHAT SO FAR:\n{last ten messages}\n\nSTUDENT QUESTION: {question}")
    r.h3("C.3 Quiz prompt")
    r.code('From this transcript create 5 multiple choice questions. Reply with JSON only: a list of\n{"question": str, "options": [4 strings], "answer": index 0-3, "explanation": str}.\n\n{transcript}')
    r.h3("C.4 Flashcard prompt")
    r.code('From this transcript create 8 flashcards of key concepts. Reply with JSON only: a list of\n{"front": str, "back": str}.\n\n{transcript}')
    r.p("**Why these wordings?** Giving the model a role (\"tutor\") sets the tone. Putting the evidence in a labelled block makes it clear what the answer must rely on. "
        "The sentence about what to do when the transcript does not cover the question prevents confident invention. \"Reply with JSON only\" together with the exact shape makes the output machine readable.")

    r.h1("Appendix D: Library and API Reference")
    r.table(["Item", "Used for", "Where in the code"], [
        ["`yt_dlp.YoutubeDL(opts).download([url])`", "Download subtitles only", "`get_transcript`"],
        ["`genai.Client(api_key=...)`", "Create the Gemini client", "`_client`"],
        ["`client.models.generate_content(model, contents)`", "Generate text", "`ask_gemini`"],
        ["`client.models.embed_content(model, contents)`", "Get embedding vectors", "`embed`"],
        ["`numpy.linalg.norm`, `@` (matrix product), `argsort`", "Normalise vectors, similarity, top-k", "`embed`, `retrieve`"],
        ["`st.cache_resource`", "Create the client once", "`_client`"],
        ["`st.session_state`", "Keep data between runs", "`main`"],
        ["`st.tabs`, `st.chat_input`, `st.chat_message`, `st.radio`, `st.expander`, `st.video`, `st.spinner`", "Interface", "`main`"],
        ["`dotenv.load_dotenv`", "Read `.env`", "module start"],
        ["`tempfile.TemporaryDirectory`", "Temporary caption folder", "`get_transcript`"],
        ["`re`, `json`, `time`, `os`", "Text patterns, JSON, waiting, paths and environment", "various"],
    ], "Libraries and calls", [7, 5, 4], 9)

    r.h1("Appendix E: Frequently Asked Questions")
    faq = [
        ("Does it download the video?", "No. Only the caption file is downloaded, to a temporary folder that is deleted at once."),
        ("Which videos work?", "Public videos that have English captions, manual or automatic. Private, age-restricted, live and caption-less videos do not work."),
        ("Do I have to pay?", "The software is free. The Gemini free tier is enough for normal study use. Heavy use may need a paid plan."),
        ("Where does my API key go?", "It stays in `.env` on your computer and is sent only to Google with each API request."),
        ("Why are very long videos slower to load?", "Every chunk of the transcript must be embedded once. The number of chunks is capped at 80 to stay inside the free quota."),
        ("Why does the application sometimes wait before answering?", "The model may be busy (503) or the quota may be reached (429). The program waits and tries again automatically."),
        ("Can I use a different model?", "Yes. Set `GEMINI_MODEL` (and `GEMINI_EMBED_MODEL`) in `.env`."),
        ("Can I use OpenAI or another provider?", "Not without changes. Only `_client`, `ask_gemini` and `embed` talk to the provider, so those three functions are what to replace."),
        ("Why is the summary generated again when I switch tabs?", "It is not. The summary is stored in the session state after the first time. Loading a new video clears it."),
        ("Why does a quiz question sometimes look wrong?", "The quiz is written by an AI from the captions, which can contain errors. Check against the video."),
        ("Can several people use it at the same time?", "The application is designed for one learner on a local machine. Streamlit keeps a separate session per browser tab, but the API key is shared."),
        ("How do I update yt-dlp?", "Run `pip install -U yt-dlp` inside the virtual environment."),
        ("How do I stop the application?", "Press Ctrl+C in the command window, or close it."),
        ("Where is the source code?", "https://github.com/Vickey-vijay/youtube-learning-assistant"),
        ("How do I run the tests?", "`python tests/run_tests.py` from the project folder."),
    ]
    for i, (q, a) in enumerate(faq, 1):
        r.p(f"**Q{i}. {q}**", align=None)
        r.p(a)

    r.h1("Appendix F: Test Program (tests/run_tests.py)")
    r.code(read("tests/run_tests.py"), 7.5)

    r.h1("Appendix G: Project Plan")
    r.fig("fig15_gantt.png", "Planned 14-week schedule")
    r.table(["Week", "Activity"], [
        ["1-2", "Literature survey, problem definition, requirement gathering"],
        ["3", "System design: architecture, data flow and technology selection"],
        ["4-5", "Transcript extraction module"],
        ["6", "Transcript cleaning, chunking and embedding-based retrieval"],
        ["7-8", "Gemini integration: chat with the video and summary generation"],
        ["9", "Quiz generation module with answer explanations"],
        ["10", "Flashcard generation module"],
        ["11-12", "Web interface development and integration of all modules"],
        ["13", "Testing on videos of different length and caption quality; fixes"],
        ["14", "Final report, presentation and demonstration"],
    ], "Project plan", [2.5, 13.5])
    r.p("Note: the speech-to-text fallback mentioned in the project abstract was not part of the delivered version; see Section 8.4.")


def lists(r):
    r.h1("List of Figures", new_page=True)
    for n, cap in r.figs:
        r.p(f"Figure {n}: {cap}", align=None).paragraph_format.line_spacing = 1.15
    r.h2("List of Tables")
    for n, cap in r.tables:
        r.p(f"Table {n}: {cap}", align=None).paragraph_format.line_spacing = 1.15


def main():
    # build the body once to learn the figure and table lists, then build the real document
    r_body = Report()
    c1.chapter1(r_body); c1.chapter2(r_body); c1.chapter3(r_body)
    c2.chapter4(r_body); c2.chapter5(r_body)
    c3.chapter6(r_body); c3.chapter7(r_body); c3.chapter8(r_body); c3.chapter9(r_body)
    c3.back(r_body)
    appendices(r_body)
    # simple approach: reuse r_body as the main document, adding front matter afterwards is awkward,
    # so instead rebuild everything in one Report with the lists inserted by position.
    r2 = Report()
    c1.front(r2)
    r2.h1("Table of Contents"); r2.toc()
    # lists use figure data from the scratch build
    r2.figs, r2.tables = r_body.figs, r_body.tables
    lists(r2)
    r2.figs, r2.tables = [], []
    c1.chapter1(r2); c1.chapter2(r2); c1.chapter3(r2)
    c2.chapter4(r2); c2.chapter5(r2)
    c3.chapter6(r2); c3.chapter7(r2); c3.chapter8(r2); c3.chapter9(r2)
    c3.back(r2)
    appendices(r2)
    out = os.path.join(HERE, "YouTube_Learning_Assistant_Report.docx")
    r2.save(out)
    print("saved", out, "figures:", len(r2.figs), "tables:", len(r2.tables))


if __name__ == "__main__":
    main()
