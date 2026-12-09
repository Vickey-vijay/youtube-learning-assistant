"""Draws all report diagrams in a hand-drawn (xkcd) style. Run: python docs/make_diagrams.py"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Ellipse

OUT = os.path.join(os.path.dirname(__file__), "diagrams")
os.makedirs(OUT, exist_ok=True)
C = {"blue": "#cfe3ff", "green": "#d5f2d0", "yellow": "#fff2b3", "pink": "#fcd5dc", "grey": "#ececec", "orange": "#ffdcb0"}


def new(w=10, h=5):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(0, w * 10); ax.set_ylim(0, h * 10); ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, c="blue", fs=10, round_=True):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.4,rounding_size=2" if round_ else "square,pad=0.2",
                                fc=C.get(c, c), ec="black", lw=1.5))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(ax, p, q, text=None, fs=8, style="-|>", ls="-", rad=0.0, off=(0, 1.5)):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=14, lw=1.4, color="black", linestyle=ls,
                                 connectionstyle=f"arc3,rad={rad}"))
    if text:
        ax.text((p[0] + q[0]) / 2 + off[0], (p[1] + q[1]) / 2 + off[1], text, ha="center", fontsize=fs, color="#1a4fa0")


def title(ax, t, w):
    ax.text(w * 5, ax.get_ylim()[1] - 3, t, ha="center", va="top", fontsize=13, weight="bold")


def save(fig, name):
    fig.savefig(os.path.join(OUT, name), dpi=170, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("saved", name)


with plt.xkcd(scale=0.6, length=100, randomness=1.5):
    # 1 context
    fig, ax = new(10, 5); title(ax, "System context", 10)
    box(ax, 3, 18, 18, 14, "Student\n(user)", "yellow")
    box(ax, 38, 15, 24, 20, "YouTube Learning\nAssistant\n(Streamlit app)", "green", 11)
    box(ax, 78, 32, 18, 10, "YouTube\n(captions)", "pink")
    box(ax, 78, 8, 18, 10, "Google\nGemini API", "orange")
    arrow(ax, (22, 28), (37, 28), "link, questions"); arrow(ax, (37, 22), (22, 22), "summary, answers")
    arrow(ax, (63, 30), (77, 36), "yt-dlp"); arrow(ax, (77, 33), (63, 33), "subtitles")
    arrow(ax, (63, 20), (77, 13), "prompts"); arrow(ax, (77, 10), (63, 17), "text, vectors")
    save(fig, "fig01_context.png")

    # 2 layered
    fig, ax = new(10, 6); title(ax, "Layered architecture", 10)
    layers = [("Presentation layer: Streamlit (sidebar, tabs, chat, radio, expanders)", "yellow"),
              ("Application layer: main(), session state, input validation, error messages", "green"),
              ("Processing layer: vtt_to_text, chunk_text, embed, retrieve, parse_json", "blue"),
              ("Integration layer: get_transcript (yt-dlp), ask_gemini, with_retry", "orange"),
              ("External services: YouTube, Gemini generate and embedding APIs", "pink")]
    for i, (t, c) in enumerate(layers):
        box(ax, 8, 46 - i * 10, 84, 7.5, t, c, 9)
        if i: arrow(ax, (50, 46 - i * 10 + 10.2), (50, 46 - i * 10 + 7.7), style="<|-|>")
    save(fig, "fig02_layers.png")

    # 3 DFD
    fig, ax = new(11, 6); title(ax, "Data flow diagram (level 1)", 11)
    box(ax, 2, 16, 14, 28, "Student", "yellow")
    box(ax, 28, 36, 22, 11, "1. Get\ntranscript", "green"); box(ax, 28, 14, 22, 11, "2. Index\n(chunk + embed)", "green")
    box(ax, 62, 36, 22, 11, "3. Summarize,\nQuiz, Cards", "green"); box(ax, 62, 14, 22, 11, "4. Answer\nquestion", "green")
    box(ax, 90, 24, 18, 12, "Gemini API", "orange")
    ax.text(30, 1, "Data stores: st.session_state (transcript, index, summary, quiz, cards, messages)", fontsize=8)
    arrow(ax, (16.4, 41), (27.6, 41), "YouTube link"); arrow(ax, (50.4, 41), (61.6, 41), "transcript")
    arrow(ax, (39, 35.6), (39, 25.4), "transcript"); arrow(ax, (50.4, 19), (61.6, 19), "vectors")
    arrow(ax, (84.4, 41), (96, 36.6), "prompt"); arrow(ax, (84.4, 19), (96, 23.6), "excerpts + question")
    ax.plot([73, 73, 9], [47.6, 51, 51], "k", lw=1.4); arrow(ax, (9, 51), (9, 44.6)); ax.text(41, 52.2, "summary, quiz, cards", fontsize=8, color="#1a4fa0", ha="center")
    ax.plot([73, 73, 9], [13.6, 7, 7], "k", lw=1.4); arrow(ax, (9, 7), (9, 15.6), style="<|-|>"); ax.text(41, 8.2, "question  /  answer", fontsize=8, color="#1a4fa0", ha="center")
    save(fig, "fig03_dfd.png")

    # 4 use case
    fig, ax = new(10, 6); title(ax, "Use case diagram", 10)
    ax.add_patch(FancyBboxPatch((30, 4), 42, 50, boxstyle="round,pad=0.4", fc="white", ec="black", lw=1.5))
    ax.text(51, 51, "YouTube Learning Assistant", ha="center", fontsize=9)
    for i, t in enumerate(["Paste YouTube link", "Read summary", "Chat with video", "Take quiz", "Revise flashcards"]):
        ax.add_patch(Ellipse((51, 44 - i * 8.5), 30, 6.5, fc=C["green"], ec="black", lw=1.3)); ax.text(51, 44 - i * 8.5, t, ha="center", va="center", fontsize=9)
        arrow(ax, (14, 28), (36, 44 - i * 8.5), style="-")
    ax.text(10, 30, "Student", ha="center", fontsize=11, weight="bold")
    ax.plot([10, 10], [20, 26], "k"); ax.plot([6, 14], [23, 23], "k"); ax.plot([10, 6], [20, 14], "k"); ax.plot([10, 14], [20, 14], "k")
    ax.add_patch(Ellipse((10, 28.5), 4, 4, fc="white", ec="black"))
    box(ax, 82, 12, 16, 9, "Gemini\nAPI", "orange"); box(ax, 82, 34, 16, 9, "YouTube", "pink")
    arrow(ax, (66, 44), (82, 38), style="-", ls="--"); arrow(ax, (66, 28), (82, 17), style="-", ls="--")
    save(fig, "fig04_usecase.png")

    # 5 transcript pipeline
    fig, ax = new(11, 4.5); title(ax, "Transcript extraction pipeline", 11)
    steps = [("YouTube\nlink", "yellow"), ("Validate\nURL", "blue"), ("yt-dlp\nsubtitles", "pink"), ("Temp .vtt\nfile", "grey"), ("vtt_to_text\ncleaning", "green"), ("Plain\ntranscript", "green")]
    for i, (t, c) in enumerate(steps):
        box(ax, 2 + i * 18, 18, 14, 12, t, c, 9)
        if i: arrow(ax, (2 + i * 18 - 3.6, 24), (2 + i * 18 - 0.2, 24))
    ax.text(55, 8, "Temporary folder is deleted automatically after reading", fontsize=9, color="#a02020", ha="center")
    save(fig, "fig05_pipeline.png")

    # 6 VTT before/after
    fig, ax = new(11, 5); title(ax, "Cleaning a caption file", 11)
    box(ax, 2, 8, 45, 32, "WEBVTT\nKind: captions\n\n00:00:00.400 --> 00:00:03.300\nthe more you open your <c>life</c>\n\n00:00:03.300 --> 00:00:06.600\nthe more you open your life\nup for display", "grey", 8, False)
    box(ax, 62, 14, 45, 20, "the more you open your life\nup for display", "green", 9, False)
    arrow(ax, (49, 24), (61, 24), "vtt_to_text"); ax.text(24, 43, "Before", ha="center"); ax.text(84, 38, "After", ha="center")
    ax.text(55, 3, "headers, timestamps, tags and repeated lines removed", fontsize=8, ha="center")
    save(fig, "fig06_vtt.png")

    # 7 chunking
    fig, ax = new(11, 4.5); title(ax, "Overlapping chunks (250 words, 40 shared)", 11)
    ax.add_patch(FancyBboxPatch((4, 30), 98, 6, boxstyle="square,pad=0.1", fc=C["grey"], ec="black", lw=1.5)); ax.text(53, 33, "full transcript (words 0 ... N)", ha="center", fontsize=9)
    for i, (x, c) in enumerate([(4, "blue"), (30, "green"), (56, "yellow"), (82, "pink")]):
        box(ax, x, 12 - (i % 2) * 5 + 4, 24, 6, f"chunk {i}", c, 9, False)
        ax.plot([x, x], [18 - (i % 2) * 5, 30], "k:", lw=0.8)
    ax.text(28, 3, "neighbouring chunks share 40 words so no sentence is cut in half", fontsize=8)
    save(fig, "fig07_chunks.png")

    # 8 sequence RAG
    fig, ax = new(11, 7.5); title(ax, "Sequence: asking a question", 11)
    actors = [("Student", 8), ("Streamlit UI", 33), ("retrieve()", 58), ("Gemini API", 84)]
    for n, x in actors:
        box(ax, x - 8, 54, 16, 6, n, "yellow", 9); ax.plot([x, x], [54, 6], "k--", lw=0.8)
    msgs = [(0, 1, 54, "types question"), (1, 2, 48, "embed(question)"), (2, 3, 42, "embedding request"), (3, 2, 36, "query vector"),
            (2, 1, 30, "top-5 chunks (cosine)"), (1, 3, 24, "prompt + excerpts + history"), (3, 1, 18, "answer text"), (1, 0, 12, "shows reply in chat")]
    for a, b, y, t in msgs:
        arrow(ax, (actors[a][1], y), (actors[b][1], y), t, off=(0, 1.2))
    save(fig, "fig08_sequence.png")

    # 9 quiz flow
    fig, ax = new(11, 4.5); title(ax, "Quiz and flashcard generation", 11)
    for i, (t, c) in enumerate([("Transcript", "yellow"), ("Prompt: 'reply with\nJSON only'", "blue"), ("Gemini", "orange"), ("parse_json\n(strip fences)", "green"), ("Radio buttons /\nexpanders", "green")]):
        box(ax, 2 + i * 21, 18, 17, 12, t, c, 9)
        if i: arrow(ax, (2 + i * 21 - 3.6, 24), (2 + i * 21 - 0.2, 24))
    ax.text(55, 8, "invalid JSON  ->  error message shown, user can press the button again", fontsize=9, color="#a02020", ha="center")
    save(fig, "fig09_quiz.png")

    # 10 state
    fig, ax = new(11, 5.5); title(ax, "Application states", 11)
    box(ax, 4, 22, 20, 12, "Empty\n(no video)", "grey"); box(ax, 36, 22, 22, 12, "Loading\n(transcript, index)", "yellow")
    box(ax, 70, 34, 22, 12, "Ready\nsummary, chat,\nquiz, cards", "green"); box(ax, 70, 8, 22, 12, "Error\n(message shown)", "pink")
    arrow(ax, (24, 28), (35.5, 28), "Load video"); arrow(ax, (58, 31), (69.5, 38), "success"); arrow(ax, (58, 25), (69.5, 16), "failure")
    ax.plot([69.5, 47, 47], [13, 13, 21.4], "k", lw=1.4); arrow(ax, (47, 21), (47, 21.6)); ax.text(58, 9.5, "fix link, try again", fontsize=8, color="#1a4fa0", ha="center")
    save(fig, "fig10_states.png")

    # 11 modules
    fig, ax = new(11, 6); title(ax, "Module (function) diagram of app.py", 11)
    box(ax, 40, 44, 26, 8, "main()  (UI)", "yellow", 10)
    mods = [("get_transcript\nvtt_to_text", 2, "pink"), ("build_index\nchunk_text\nembed", 22, "green"), ("retrieve", 42, "green"), ("summarize\nanswer", 62, "blue"), ("make_quiz\nmake_flashcards\nparse_json", 82, "blue")]
    for t, x, c in mods:
        box(ax, x, 24, 20, 11, t, c, 8.5); arrow(ax, (53, 43.6), (x + 10, 35.6))
    box(ax, 22, 4, 82, 8, "ask_gemini  /  with_retry  /  _client   (integration layer)", "orange", 9)
    for x in (32, 52, 72, 92): arrow(ax, (x, 23.6), (x, 12.6))
    save(fig, "fig11_modules.png")

    # 12 session state
    fig, ax = new(10, 5.5); title(ax, "Data kept in st.session_state", 10)
    rows = [("link", "str", "last submitted URL"), ("transcript", "str", "cleaned text"), ("index", "dict", "chunks + vectors"), ("summary", "str", "markdown bullets"),
            ("quiz", "list[dict]", "question, options, answer, explanation"), ("cards", "list[dict]", "front, back"), ("messages", "list[dict]", "role, content")]
    ax.text(10, 50, "key", weight="bold"); ax.text(32, 50, "type", weight="bold"); ax.text(55, 50, "meaning", weight="bold")
    for i, (a, b, c) in enumerate(rows):
        y = 42 - i * 6
        box(ax, 4, y, 80, 5, "", "grey" if i % 2 else "white", 8, False)
        ax.text(10, y + 2.5, a, va="center", fontsize=9); ax.text(32, y + 2.5, b, va="center", fontsize=9); ax.text(55, y + 2.5, c, va="center", fontsize=9)
    save(fig, "fig12_session.png")

    # 13 retry
    fig, ax = new(11, 6); title(ax, "Retry logic for temporary Gemini errors", 11)
    box(ax, 2, 20, 16, 10, "Call\nGemini", "blue"); box(ax, 28, 20, 16, 10, "Success?", "yellow"); box(ax, 56, 36, 20, 8, "Return result", "green")
    box(ax, 56, 20, 22, 10, "503 / 429 and\ntries left?", "yellow"); box(ax, 88, 20, 18, 10, "Wait\n(2s.. or 20s..)", "orange"); box(ax, 56, 4, 22, 10, "Raise error\nshown in UI", "pink")
    arrow(ax, (18.4, 25), (27.6, 25)); arrow(ax, (44.4, 27), (55.6, 39), "yes"); arrow(ax, (44.4, 25), (55.6, 25), "no")
    arrow(ax, (78.4, 25), (87.6, 25), "yes"); arrow(ax, (67, 19.6), (67, 14.4), "no")
    ax.plot([97, 97, 10], [30.6, 49, 49], "k", lw=1.4); arrow(ax, (10, 49), (10, 30.8)); ax.text(53, 50.5, "try again", fontsize=8, color="#1a4fa0", ha="center")
    save(fig, "fig13_retry.png")

    # 14 setup flow
    fig, ax = new(11, 4.5); title(ax, "Installation and first run", 11)
    for i, (t, c) in enumerate([("Install\nPython 3.10+", "grey"), ("Download repo\n(GitHub ZIP)", "yellow"), ("Run\nsetup.bat", "blue"), ("Paste key\nin .env", "orange"), ("Run\nrun.bat", "green"), ("Open\nlocalhost:8501", "green")]):
        box(ax, 2 + i * 18, 18, 14, 12, t, c, 9)
        if i: arrow(ax, (2 + i * 18 - 3.6, 24), (2 + i * 18 - 0.2, 24))
    save(fig, "fig14_setup.png")

    # 15 gantt
    fig, ax = new(11, 5.5); title(ax, "Project plan (14 weeks)", 11)
    plan = [("Literature survey, requirements", 1, 2), ("System design", 3, 1), ("Transcript module", 4, 2), ("Chunking and retrieval", 6, 1), ("Gemini chat + summary", 7, 2),
            ("Quiz module", 9, 1), ("Flashcard module", 10, 1), ("Web interface + integration", 11, 2), ("Testing and fixes", 13, 1), ("Report and demo", 14, 1)]
    for i, (t, s, d) in enumerate(plan):
        y = 46 - i * 4.4
        ax.text(1, y + 1.5, t, fontsize=8, va="center")
        ax.add_patch(FancyBboxPatch((38 + (s - 1) * 4.4, y), d * 4.4 - 0.4, 3, boxstyle="square,pad=0.1", fc=C["green"], ec="black"))
    for w in range(1, 15): ax.text(38 + (w - 1) * 4.4 + 2, 49, str(w), fontsize=7, ha="center")
    ax.text(70, 52, "week", fontsize=8, ha="center")
    save(fig, "fig15_gantt.png")

    # 16 deployment
    fig, ax = new(11, 5); title(ax, "Deployment view (local machine)", 11)
    ax.add_patch(FancyBboxPatch((3, 5), 62, 38, boxstyle="round,pad=0.4", fc="#fafafa", ec="black", lw=1.5, ls="--")); ax.text(34, 40, "Student's computer", ha="center", fontsize=9)
    box(ax, 7, 14, 22, 15, "Browser\nlocalhost:8501", "yellow"); box(ax, 38, 14, 22, 15, "Python process\nStreamlit + app.py", "green")
    arrow(ax, (29.4, 23), (37.6, 23), style="<|-|>"); box(ax, 78, 30, 24, 10, "YouTube servers", "pink"); box(ax, 78, 10, 24, 10, "Gemini API (Google)", "orange")
    arrow(ax, (60.5, 26), (77.6, 33), "HTTPS"); arrow(ax, (60.5, 18), (77.6, 14), "HTTPS + API key")
    ax.text(34, 7, ".env holds the key (never uploaded)", fontsize=8, ha="center", color="#a02020")
    save(fig, "fig16_deploy.png")

    # 17 error handling
    fig, ax = new(11, 5.5); title(ax, "Error handling decisions", 11)
    box(ax, 40, 44, 24, 8, "User presses Load video", "yellow"); box(ax, 40, 32, 24, 8, "Valid YouTube link?", "blue")
    box(ax, 4, 32, 24, 8, "Show: paste a valid link", "pink"); box(ax, 40, 20, 24, 8, "English captions found?", "blue")
    box(ax, 4, 20, 24, 8, "Show: no subtitles", "pink"); box(ax, 76, 20, 24, 8, "Transcript ready", "green"); box(ax, 76, 6, 26, 8, "Gemini error ->\nretry, then message", "orange")
    arrow(ax, (52, 44), (52, 40.4)); arrow(ax, (39.6, 36), (28.4, 36), "no"); arrow(ax, (52, 32), (52, 28.4), "yes")
    arrow(ax, (39.6, 24), (28.4, 24), "no"); arrow(ax, (64.4, 24), (75.6, 24), "yes"); arrow(ax, (88, 19.6), (88, 14.4))
    save(fig, "fig17_errors.png")

    # 18 test chart from real data
    rp = os.path.join(os.path.dirname(__file__), "test_results.json")
    if os.path.exists(rp):
        live = [r for r in json.load(open(rp))["live"] if r.get("status") == "OK"]
        if live:
            fig, ax = plt.subplots(figsize=(9, 4.5))
            names = [r["case"].split(" (")[0] for r in live]
            ax.bar(names, [r["transcript_seconds"] for r in live], label="transcript", color=C["pink"], ec="black")
            ax.bar(names, [r.get("index_seconds", 0) for r in live], bottom=[r["transcript_seconds"] for r in live], label="index", color=C["green"], ec="black")
            ax.bar(names, [r["answer_seconds"] for r in live], bottom=[r["transcript_seconds"] + r.get("index_seconds", 0) for r in live], label="answer", color=C["orange"], ec="black")
            ax.set_ylabel("seconds"); ax.set_title("Measured processing time"); ax.legend()
            save(fig, "fig18_timing.png")
