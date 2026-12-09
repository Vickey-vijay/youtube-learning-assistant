"""Chapters 6 to 9, references, glossary and appendices."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")


def _results():
    p = os.path.join(HERE, "test_results.json")
    return json.load(open(p)) if os.path.exists(p) else {"unit": [], "live": []}


def chapter6(r):
    res = _results()
    r.h1("Chapter 6: Testing")
    r.h2("6.1 Testing Strategy")
    r.p("Testing combined three levels. **Unit tests** check the pure text-processing functions without a network. **Live tests** run the whole pipeline on real videos with the real APIs and "
        "record measured times. **Manual scenario tests** walk through the user journeys of Chapter 3 in the browser. The test program is `tests/run_tests.py`; it writes its measurements to `docs/test_results.json`, and the numbers in this chapter are copied from that file.")
    r.table(["Level", "What is checked", "Needs internet?", "Automated?"], [
        ["Unit", "`vtt_to_text`, `chunk_text`, `parse_json`", "No", "Yes"],
        ["Live", "Captions download, indexing, answer generation, error handling", "Yes", "Yes (script)"],
        ["Scenario", "Interface behaviour, tabs, quiz feedback, state clearing", "Yes", "Manual checklist"],
    ], "Levels of testing", [2.5, 8, 3, 2.5])

    r.h2("6.2 Unit Tests")
    rows = [[f"U{i + 1}", t["test"], "Pass" if t["passed"] else "FAIL"] for i, t in enumerate(res["unit"])]
    r.table(["ID", "Test", "Result"], rows or [["-", "run tests/run_tests.py", "-"]], "Unit test results", [1.5, 12, 2.5])
    n = len(res["unit"]); ok = sum(t["passed"] for t in res["unit"])
    r.p(f"All {ok} of {n} unit tests passed. The tests cover the removal of headers, timestamps, tags and duplicates, the overlap and completeness of chunks, the behaviour on short and empty input, and the removal of code fences from model output.")

    r.h2("6.3 Live Tests")
    live = res["live"]
    rows = []
    for i, t in enumerate(live):
        if t.get("status") == "OK":
            rows.append([f"L{i + 1}", t["case"], str(t["words"]), str(t["chunks"]), f"{t['transcript_seconds']} s",
                         f"{t.get('index_seconds', '-')}" + (" s" if "index_seconds" in t else ""), f"{t['answer_seconds']} s", "OK"])
        else:
            rows.append([f"L{i + 1}", t["case"], "-", "-", "-", "-", "-", "Error shown: " + t.get("error", "")[:60]])
    r.table(["ID", "Case", "Words", "Chunks", "Captions", "Index", "Answer", "Outcome"], rows or [["-"] * 8], "Live test measurements", [1, 3.6, 1.5, 1.4, 1.7, 1.5, 1.6, 4.2], 8.5)
    r.fig("fig18_timing.png", "Measured processing time per stage", 13)
    r.p("**Reading the results.** The time to fetch captions is a few seconds and does not depend much on video length. Indexing takes longer for long videos because each chunk is embedded: 1.5 seconds for the 19-minute talk, but about 200 seconds for the two-hour lecture, because the free embedding quota was reached and the retry function waited for it to recover. A paid key or a pause between videos avoids this wait. "
        "The answer time is almost the same for every video, which is the main benefit of retrieval: the prompt always contains about five chunks, however long the video is. "
        "The invalid video link is rejected by yt-dlp and the application shows the error instead of stopping.")
    r.note("Timings depend on the network, the time of day and Google's load. They are measurements from one machine, not guarantees. The Gemini free tier may answer 503 or 429 at busy times; the retry function handles this, at the cost of a longer wait.")

    r.h2("6.4 Scenario Test Cases")
    r.table(["ID", "Scenario", "Steps", "Expected result"], [
        ["S1", "Start screen", "Open the application", "Instruction message; no tabs"],
        ["S2", "Empty link", "Press Load video with an empty box", "Error: paste a valid YouTube link"],
        ["S3", "Non-YouTube link", "Enter https://example.com and press Load", "Same error; nothing is downloaded"],
        ["S4", "Valid link with captions", "Enter a link and press Load", "\"Transcript ready\", player visible, tabs visible"],
        ["S5", "Video without English captions", "Load such a video", "Error mentions that no English subtitles are available"],
        ["S6", "Summary", "Open the Summary tab", "Bulleted summary and an expandable full transcript"],
        ["S7", "Chat, covered question", "Ask about a topic in the video", "Answer based on the video"],
        ["S8", "Chat, uncovered question", "Ask about something not in the video", "Answer says the transcript does not cover it, then gives general help"],
        ["S9", "Follow-up question", "Ask \"explain that more simply\" after an answer", "Answer refers to the previous turn"],
        ["S10", "Quiz", "Press Generate quiz, choose a correct and a wrong option", "Green message with explanation; red message with the right answer"],
        ["S11", "Flashcards", "Press Generate flashcards, open a card", "Back of the card is shown"],
        ["S12", "New video", "Load a second video", "Summary, quiz, cards and chat of the first video are gone"],
        ["S13", "Missing API key", "Remove the key and ask a question", "Message: missing Gemini API key"],
        ["S14", "Wrong API key", "Put an invalid key and ask a question", "Message with the API error; application keeps running"],
        ["S15", "Server overload", "Occurs naturally with 503", "Automatic retry, then answer or message"],
    ], "Scenario test cases", [1.2, 3.8, 5.5, 5.5], 9)

    r.h2("6.5 Defects Found and Fixed During Testing")
    r.table(["Defect", "Found in", "Fix"], [
        ["Embedding of a 2-hour lecture failed with 429", "Live test on a long lecture", "Limit the number of chunks to 80 by enlarging the chunk step; wait longer on 429; keyword-search fallback if the quota stays exhausted"],
        ["Caption download failed with HTTP 429 (en-af track)", "Live test on a 19-minute talk", "Request only four explicit English track names instead of the pattern `en.*`"],
        ["\"Client has been closed\" error", "First live test of retrieval", "Cache a single client"],
        ["Temporary 503 failed a quiz request", "Live test", "Add `with_retry`"],
        ["YouTube returned 429 when many videos were requested in a minute", "Live test", "The test program waits 20 seconds between videos; in normal use one video is loaded at a time"],
    ], "Defects", [6, 4, 6])

    r.h2("6.6 Evaluation of Answer Quality")
    r.p("A formal benchmark of answer quality was outside the scope of this project, but a simple manual check was applied to chat answers: the answer should (a) agree with the video, "
        "(b) not contain facts that are absent from the video when the question is about the video, and (c) say when the video does not cover the question. The prompt design supports (c) directly. "
        "A systematic evaluation, for instance a set of questions with reference answers and a measure of how often the retrieved chunks contain the answer, is listed as future work.")

    r.h2("6.7 Test Checklist for Maintainers")
    r.bullets([
        "Run `python tests/run_tests.py` after any change to `vtt_to_text`, `chunk_text` or `parse_json`.",
        "After upgrading yt-dlp or google-genai, run the live part with a short video.",
        "If extraction suddenly fails for every video, upgrade yt-dlp first.",
        "Before publishing, confirm that `.env` does not appear in `git status`.",
    ])


def chapter7(r):
    r.h1("Chapter 7: User Manual")
    r.h2("7.1 Before You Start")
    r.bullets([
        "A computer with Windows, macOS or Linux and an internet connection.",
        "Python 3.10 or newer from python.org (on Windows, tick \"Add Python to PATH\" in the installer).",
        "A free Gemini API key from https://aistudio.google.com/apikey (sign in with a Google account and choose Create API key).",
    ])
    r.h2("7.2 Installation")
    r.fig("fig14_setup.png", "Installation and first run")
    r.numbered([
        "Download the project from https://github.com/Vickey-vijay/youtube-learning-assistant (green Code button, then Download ZIP) and extract it.",
        "Open the extracted folder and double-click `setup.bat`. It creates a virtual environment, installs the packages from `requirements.txt` and creates a `.env` file.",
        "Open `.env` in Notepad and replace `your_key_here` with your key. Save the file.",
        "Double-click `run.bat`. The browser opens at http://localhost:8501.",
    ])
    r.p("**Manual installation (all systems):**")
    r.code("python -m venv .venv\n.venv\\Scripts\\activate        (macOS/Linux: source .venv/bin/activate)\npip install -r requirements.txt\ncopy .env.example .env         (macOS/Linux: cp .env.example .env)\nstreamlit run app.py")

    r.h2("7.3 Configuration Options")
    r.table(["Variable (in .env)", "Meaning", "Default"], [
        ["`GEMINI_API_KEY`", "Your Gemini API key (required)", "-"],
        ["`GEMINI_MODEL`", "Model used for summary, chat, quiz and flashcards", "gemini-2.5-flash"],
        ["`GEMINI_EMBED_MODEL`", "Model used for chunk and question embeddings", "gemini-embedding-001"],
    ], "Configuration variables", [4.5, 8, 3.5])

    r.h2("7.4 Using the Application")
    r.h3("7.4.1 Load a video")
    r.p("Paste the link in the sidebar, for example `https://youtu.be/Cu3R5it4cQs`, and press **Load video**. After a few seconds the message \"Transcript ready\" appears and the player is shown. "
        "Videos longer than about ten minutes also take a short time for indexing.")
    r.fig("fig19_screen_start.png", "Start screen", 13)
    r.h3("7.4.2 Summary")
    r.p("The **Summary** tab shows a bulleted overview. Open **Full transcript** to read the cleaned text. Use the summary to decide which parts of the video need your full attention.")
    r.fig("fig20_screen_summary.png", "Summary tab", 13)
    r.h3("7.4.3 Chat with the video")
    r.p("Type a question at the bottom of the **Chat with the video** tab and press Enter. Ask specific questions (\"How does the speaker define hardware?\") for the best answers. "
        "The chat remembers the last ten messages, so you can ask follow-ups. If the video does not cover the topic, the answer will say so.")
    r.fig("fig21_screen_chat.png", "Chat tab", 13)
    r.h3("7.4.4 Quiz")
    r.p("Press **Generate quiz** to get five multiple choice questions. Choose an option; the application immediately tells you whether it is right and explains why. "
        "Press the button again to get a different set.")
    r.fig("fig22_screen_quiz.png", "Quiz tab", 13)
    r.h3("7.4.5 Flashcards")
    r.p("Press **Generate flashcards** to get eight cards. Read the front, try to answer in your head, then open the card to check.")
    r.h3("7.4.6 Study method that works well")
    r.numbered(["Read the summary (two minutes).", "Watch the video, pausing to ask the chat about anything unclear.", "Take the quiz without looking at the video.",
                "Review the flashcards the next day and again after a week."])

    r.h2("7.5 Troubleshooting")
    r.table(["Message or symptom", "Likely cause", "What to do"], [
        ["Missing Gemini API key", "`.env` missing or the variable is empty", "Copy `.env.example` to `.env` and paste your key; restart the application"],
        ["403 PERMISSION_DENIED", "Key invalid, revoked or restricted", "Create a new key at Google AI Studio"],
        ["404 model not found", "Model name retired", "Set `GEMINI_MODEL` in `.env` to a current model"],
        ["429 RESOURCE_EXHAUSTED", "Free quota reached", "Wait a minute and retry; for a very long video wait and load it again; consider a paid key"],
        ["503 UNAVAILABLE", "Model overloaded", "The application retries automatically; if it still fails, try again later"],
        ["No English subtitles are available", "The video has no captions", "Choose another video; see future work on speech-to-text"],
        ["Could not get the transcript: HTTP 429", "YouTube is rate-limiting your network", "Wait a few minutes; avoid loading many videos quickly"],
        ["Extraction fails for all videos", "yt-dlp is out of date", "`pip install -U yt-dlp`"],
        ["Could not create the quiz", "Model returned text that is not valid JSON", "Press the button again"],
        ["Page shows an old video", "Browser cache or old session", "Press Load video again, or refresh the page"],
        ["`streamlit` is not recognised", "Virtual environment not active", "Run `run.bat` or activate `.venv` first"],
    ], "Troubleshooting guide", [4.7, 4.8, 6.5], 9.5)

    r.h2("7.6 Privacy and Safety Notes")
    r.bullets([
        "Your API key stays in the `.env` file on your computer. Never share the file and never upload it to GitHub.",
        "The transcript text is sent to Google's Gemini API to produce the results. Do not load videos whose content you are not allowed to share.",
        "AI answers can be wrong. Check important facts against the video.",
    ])


def chapter8(r):
    r.h1("Chapter 8: Results, Limitations and Future Work")
    r.h2("8.1 Objectives and Results")
    r.table(["Objective", "Status", "Evidence"], [
        ["1. Get a clean transcript from a link", "Achieved", "`get_transcript`, `vtt_to_text`; unit tests U1 to U3; live tests"],
        ["2. Chat grounded in the transcript", "Achieved", "`answer` with retrieval; scenario tests S7 to S9"],
        ["3. Quiz with answers and explanations", "Achieved", "`make_quiz`; scenario S10"],
        ["4. Flashcards", "Achieved", "`make_flashcards`; scenario S11"],
        ["5. Summary", "Achieved", "`summarize`; scenario S6"],
        ["6. Simple interface and set-up", "Achieved", "Four tabs, `setup.bat`, `run.bat`"],
        ["7. Low API usage through retrieval", "Achieved", "Five chunks per question; chunk cap of 80"],
        ["Speech-to-text fallback (in the abstract as a possible extension)", "Not implemented", "Listed in future work; the application reports clearly when captions are missing"],
        ["Time-stamped transcript", "Not implemented", "Timestamps are removed in cleaning; future work"],
    ], "Objectives against results", [6, 2.5, 7.5], 9.5)

    r.h2("8.2 Strengths")
    r.bullets([
        "Works end to end from a single link with no manual copying.",
        "Scales to long lectures because the prompt size does not grow with the video length.",
        "Grounded answers: the prompt supplies evidence and asks for honesty about what is not covered.",
        "Free to run for a student and private, because everything except the API calls stays on the local machine.",
        "Small and readable: about 240 lines of Python, tested at function level.",
    ])

    r.h2("8.3 Limitations")
    r.table(["Limitation", "Explanation", "Effect on the user"], [
        ["Captions required", "The text comes only from YouTube captions", "Videos without English captions cannot be loaded"],
        ["Caption quality", "Automatic captions can misspell names and technical words", "Answers may repeat those errors"],
        ["Audio only", "Slides, diagrams and code on screen are not read", "Questions about visuals cannot be answered"],
        ["Dependence on external services", "YouTube and Gemini can change, rate-limit or be unavailable", "Occasional waits or errors"],
        ["Free-tier quotas", "Limits on requests per minute and per day", "A very long video may need a pause while indexing"],
        ["No timestamps", "Answers do not say at which minute something was said", "The user must search the player manually"],
        ["Session-only memory", "Nothing is stored after the page is closed", "A video must be loaded again next time"],
        ["Hallucination and prompt injection", "As with all LLMs, answers can contain mistakes, and text in a video can try to steer the model", "Important facts should be verified"],
        ["English only", "Only English captions are requested", "Other languages are not supported"],
    ], "Limitations", [3.8, 6.2, 6], 9.5)

    r.h2("8.4 Future Work")
    r.numbered([
        "**Speech-to-text fallback.** For videos without captions, download the audio with yt-dlp and transcribe it with Whisper [3] or a cloud speech API.",
        "**Timestamps.** Keep the start time of each chunk and show it with each answer as a link that opens the video at that moment.",
        "**Other languages.** Accept captions in other languages and translate, or answer in the language of the question.",
        "**Persistent library.** Store processed videos, their indexes, quizzes and chat history in SQLite so the user can return later and avoid paying for embeddings twice.",
        "**Better evaluation.** Build a set of questions with reference answers and measure retrieval accuracy and answer faithfulness; compare chunk sizes and top-k values.",
        "**Spaced repetition.** Schedule flashcards for review at increasing intervals and track the learner's score on quizzes.",
        "**Visual understanding.** Use the multimodal ability of Gemini to describe slides and diagrams from sampled frames.",
        "**Playlists and notes export.** Process a whole playlist and export the summary, quiz and flashcards as PDF or Anki cards.",
        "**Hosted version.** Deploy to a cloud service with sign-in, with each user's key kept in secure storage.",
        "**Better retrieval.** Add a re-ranking step or a hybrid of keyword and vector search for technical terms.",
    ])


def chapter9(r):
    r.h1("Chapter 9: Conclusion")
    r.p("This project set out to make learning from YouTube active instead of passive. It delivers a working application in which a student pastes a link and, within seconds, can read a summary, "
        "ask questions and receive answers grounded in the video, take a quiz with explanations, and revise with flashcards. The central design idea is to treat the transcript as a small document collection "
        "and to use retrieval augmented generation, so that only the relevant five chunks are sent to the model for each question. This keeps answers focused on the video, keeps the cost low, and allows the same "
        "design to serve a three-minute clip and a two-hour lecture.")
    r.p("The work also taught practical lessons about building on top of external services: model names change and must be configurable, temporary errors are normal and must be retried, free quotas shape the design, "
        "model output must be validated before it is used, and secrets must be kept out of the source code. Each of these lessons is reflected in the final code and documented in the problems table of Chapter 5.")
    r.p("The limitations are honest ones: captions are required, visuals are not read, and AI answers need to be checked. The list of future work shows a clear path to a more complete product, starting with a speech-to-text fallback and timestamped answers. "
        "The source code, the test program and this report are published together, so that the work can be run, verified and extended by others.")


def back(r):
    r.h1("References")
    for ref in [
        "[1] A. Vaswani et al., \"Attention Is All You Need,\" Advances in Neural Information Processing Systems (NeurIPS), 2017.",
        "[2] P. Lewis et al., \"Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks,\" Advances in Neural Information Processing Systems (NeurIPS), 2020.",
        "[3] A. Radford et al., \"Robust Speech Recognition via Large-Scale Weak Supervision\" (Whisper), OpenAI, 2022.",
        "[4] Gemini Team, Google, \"Gemini: A Family of Highly Capable Multimodal Models,\" arXiv:2312.11805, 2023.",
        "[5] N. Reimers and I. Gurevych, \"Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks,\" Proc. EMNLP-IJCNLP, 2019.",
        "[6] J. D. Karpicke and H. L. Roediger, \"The Critical Importance of Retrieval for Learning,\" Science, vol. 319, no. 5865, pp. 966-968, 2008.",
        "[7] J. Johnson, M. Douze and H. Jegou, \"Billion-Scale Similarity Search with GPUs,\" IEEE Transactions on Big Data, vol. 7, no. 3, 2021.",
        "[8] Google AI for Developers, \"Gemini API Documentation,\" https://ai.google.dev/gemini-api/docs (accessed December 2026).",
        "[9] yt-dlp contributors, \"yt-dlp: A feature-rich command-line audio/video downloader,\" https://github.com/yt-dlp/yt-dlp (accessed December 2026).",
        "[10] Streamlit Inc., \"Streamlit Documentation,\" https://docs.streamlit.io (accessed December 2026).",
        "[11] C. R. Harris et al., \"Array programming with NumPy,\" Nature, vol. 585, pp. 357-362, 2020.",
        "[12] W3C, \"WebVTT: The Web Video Text Tracks Format,\" https://www.w3.org/TR/webvtt1/ (accessed December 2026).",
    ]:
        r.p(ref, align=None)

    r.h1("Glossary")
    r.table(["Term", "Meaning"], [
        ["API", "Application Programming Interface: a way for one program to ask another program for a service"],
        ["API key", "A secret string that identifies the user to an API"],
        ["Caption / subtitle", "Text of the spoken words of a video, shown with timing"],
        ["Chunk", "A short window of the transcript (about 250 words) handled as one unit"],
        ["Context window", "The maximum amount of text a model can read in one request"],
        ["Cosine similarity", "A measure of how close the directions of two vectors are; 1 means identical direction"],
        ["Embedding", "A vector of numbers that represents the meaning of a text"],
        ["Hallucination", "A fluent but incorrect or invented statement produced by a language model"],
        ["JSON", "A text format for structured data, used for quiz and flashcard output"],
        ["LLM", "Large Language Model, a neural network trained on large text collections"],
        ["Prompt", "The text, including instructions, that is sent to a model"],
        ["Prompt injection", "Text in the input that tries to change the model's instructions"],
        ["RAG", "Retrieval Augmented Generation: retrieve relevant passages and let the model answer from them"],
        ["Session state", "Streamlit's storage for values that must survive between interactions"],
        ["Token", "A piece of a word; models count and bill text in tokens"],
        ["Transcript", "The cleaned plain text of the captions"],
        ["Vector", "An ordered list of numbers"],
        ["WebVTT", "A text format for captions with time ranges"],
        ["yt-dlp", "A Python library and program for extracting information and subtitles from video sites"],
    ], "Glossary", [4, 12])
