"""Chapters 4 and 5."""
import ast
import os

APP = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app.py")
_SRC = open(APP, encoding="utf-8").read()
_TREE = ast.parse(_SRC)


def src(name):
    """Return the exact source text of a top-level function in app.py."""
    lines = _SRC.split("\n")
    for node in _TREE.body:
        if isinstance(node, ast.FunctionDef) and node.name == name:
            start = (node.decorator_list[0].lineno if node.decorator_list else node.lineno) - 1
            return "\n".join(lines[start:node.end_lineno])
    raise KeyError(name)


def chapter4(r):
    r.h1("Chapter 4: System Design")
    r.h2("4.1 Design Goals")
    r.bullets([
        "**Simple.** One file, short functions, no database and no server of our own.",
        "**Grounded.** Answers must come from the transcript, so the prompt supplies the evidence and tells the model what to do when the evidence is missing.",
        "**Economical.** Send as few tokens as possible: chunk, embed, retrieve.",
        "**Resilient.** Expect bad links, missing captions, overloaded APIs and malformed model output, and show a helpful message in each case.",
        "**Private.** Keep the key in a local file and keep user data in the session only.",
    ])

    r.h2("4.2 System Context")
    r.p("The application sits between the student and two external services. The student interacts only with the web page. The application contacts YouTube, through yt-dlp, to "
        "fetch captions, and contacts the Gemini API for embeddings and for text generation.")
    r.fig("fig01_context.png", "System context diagram")

    r.h2("4.3 Architecture")
    r.p("The code is organised in five layers. Each layer talks only to the layer directly below it, which keeps the functions independent and easy to test. "
        "For example, the unit tests call `vtt_to_text` and `chunk_text` directly without a browser and without a network connection.")
    r.fig("fig02_layers.png", "Layered architecture of the application")
    r.table(["Layer", "Responsibility", "Functions"], [
        ["Presentation", "Draw widgets and show results", "Streamlit calls inside `main()`"],
        ["Application", "Validate input, hold state, choose between whole transcript and retrieval", "`main()`, `answer()`"],
        ["Processing", "Pure text and vector operations", "`vtt_to_text`, `chunk_text`, `embed`, `retrieve`, `parse_json`"],
        ["Integration", "Talk to external services", "`get_transcript`, `ask_gemini`, `with_retry`, `_client`"],
        ["External", "Provide captions and AI models", "YouTube, Gemini generate and embedding APIs"],
    ], "Layers and their functions", [3, 7, 6])

    r.h2("4.4 Data Flow")
    r.p("The figure below shows the data flow at level 1. The student supplies a link. Process 1 produces a transcript. Process 2 turns the transcript into an index of chunks and vectors. "
        "Process 3 sends the transcript to Gemini to create the summary, quiz and flashcards. Process 4 answers questions using the retrieved chunks. All intermediate data is kept in the session state.")
    r.fig("fig03_dfd.png", "Data flow diagram, level 1")

    r.h2("4.5 Module Design")
    r.fig("fig11_modules.png", "Functions of app.py and their dependencies")
    r.table(["Function", "Input", "Output", "Purpose"], [
        ["`vtt_to_text`", "WebVTT text", "plain text", "Remove headers, timestamps, tags and duplicate lines"],
        ["`get_transcript`", "YouTube link", "plain text", "Download English captions with yt-dlp to a temporary folder and clean them"],
        ["`_client`", "API key", "Gemini client", "Create the API client once and cache it"],
        ["`with_retry`", "a function", "its result", "Call it again after a wait if the error is temporary"],
        ["`ask_gemini`", "prompt", "answer text", "Send a prompt to the generation model"],
        ["`chunk_text`", "text, size, overlap", "list of chunks", "Split into overlapping word windows"],
        ["`embed`", "list of texts", "normalised matrix", "Get vectors from the embedding model"],
        ["`build_index`", "transcript", "dict (chunks, vectors)", "Choose chunk size, chunk, embed"],
        ["`retrieve`", "index, question", "text of top chunks", "Cosine-similarity search"],
        ["`summarize`", "transcript", "markdown bullets", "Summary prompt"],
        ["`answer`", "transcript, history, question, index", "answer text", "Build the question prompt from excerpts and history"],
        ["`parse_json`", "model text", "Python object", "Strip code fences and parse JSON"],
        ["`make_quiz`", "transcript, n", "list of questions", "Quiz prompt and parsing"],
        ["`make_flashcards`", "transcript, n", "list of cards", "Flashcard prompt and parsing"],
        ["`main`", "none", "web page", "Draw the interface and connect everything"],
    ], "Functions of the application", [3, 3.5, 3.5, 6], 9.5)

    r.h2("4.6 Question Answering Sequence")
    r.p("When the user types a question, the interface calls `answer`. If an index exists the question is embedded, compared with every chunk vector, and the five most similar "
        "chunks are placed in the prompt together with the recent conversation. Gemini returns the answer, which is shown in the chat and stored in the history.")
    r.fig("fig08_sequence.png", "Sequence diagram for a chat question")

    r.h2("4.7 Transcript Pipeline")
    r.fig("fig05_pipeline.png", "Transcript extraction pipeline")
    r.p("The caption file is written to a temporary folder that Python removes automatically when the function ends, so no transcript files remain on the disk. "
        "The earlier prototype wrote to a fixed folder and deleted the previous file on every page refresh; the temporary folder avoids both problems.")

    r.h2("4.8 Quiz and Flashcard Generation")
    r.p("Quizzes and flashcards are requested as JSON because JSON can be turned directly into interface elements. The prompt gives the exact shape of the data. "
        "Models sometimes wrap JSON in Markdown code fences, so `parse_json` removes them before parsing. If parsing still fails the user sees a message and may press the button again.")
    r.fig("fig09_quiz.png", "Quiz and flashcard generation flow")
    r.code('Quiz item:   {"question": str, "options": [4 strings], "answer": 0-3, "explanation": str}\nFlashcard:   {"front": str, "back": str}')

    r.h2("4.9 Application State")
    r.p("Streamlit re-runs the script on every interaction, so anything that must persist is stored in `st.session_state`. The seven keys are listed in the figure below. "
        "Loading a new video clears the summary, quiz, flashcards, index and chat history so that results of the old video can never appear under the new one.")
    r.fig("fig12_session.png", "Keys stored in the session state")
    r.fig("fig10_states.png", "State diagram of the application")

    r.h2("4.10 Design of the Retrieval Parameters")
    r.table(["Parameter", "Value", "Reason"], [
        ["`CHUNK_WORDS`", "250", "About one minute of speech; large enough to hold a complete idea, small enough to be specific"],
        ["`CHUNK_OVERLAP`", "40", "Ideas that straddle a boundary appear in both neighbours"],
        ["`TOP_K`", "5", "About 1,250 words of evidence per question, far below the size of a long transcript"],
        ["`RAG_MIN_WORDS`", "1,500", "Below this size the whole transcript is cheaper and more accurate than retrieval"],
        ["`MAX_CHUNKS`", "80", "Keeps embedding requests under the free per-minute limit; the step between chunks grows for very long videos"],
    ], "Retrieval parameters", [3.5, 2, 10.5])
    r.p("For a very long video the chunk size is increased so that the number of chunks never exceeds `MAX_CHUNKS`. For example a 23,584-word lecture "
        "would give 113 chunks of 250 words, which exceeds the free per-minute embedding quota, so the step grows to ceil(23,584 / 80) = 295 words (chunk size 335) and the index has 80 chunks.")

    r.h2("4.11 Prompt Design")
    r.p("Prompts are short and give the model a role, the evidence, and the task. Three principles were applied. The summary prompt asks for bullet points so the result is scannable. "
        "The chat prompt tells the model to use the transcript, to say so when the transcript does not cover a question, and only then to help with general knowledge, which "
        "discourages invented facts about the video. The quiz and flashcard prompts say \"Reply with JSON only\" and give the data shape. The complete prompts are in Appendix C.")

    r.h2("4.12 User Interface Design")
    r.p("The interface has a sidebar for input and a main area for results. The sidebar holds the link box, the Load video button and, after loading, an embedded player. The main area shows four tabs: "
        "Summary, Chat with the video, Quiz and Flashcards. Before a video is loaded the main area shows one instruction instead of empty tabs. The wireframes below show the main screens.")
    r.fig("fig19_screen_start.png", "Wireframe: start screen", 14)
    r.fig("fig20_screen_summary.png", "Wireframe: summary tab", 14)
    r.fig("fig21_screen_chat.png", "Wireframe: chat tab", 14)
    r.fig("fig22_screen_quiz.png", "Wireframe: quiz tab", 14)

    r.h2("4.13 Error Handling Design")
    r.fig("fig17_errors.png", "Decisions taken when a video is loaded")
    r.fig("fig13_retry.png", "Retry logic for temporary API errors")
    r.p("The retry function waits 2, 4, 8 seconds and so on for overload errors (503), and 20, 40, 60 seconds and so on for rate-limit errors (429), because a per-minute quota needs about a minute to recover. "
        "Errors that are not temporary, such as an invalid key (403), are raised immediately so the user is not left waiting.")

    r.h2("4.14 Security Design")
    r.bullets([
        "The API key is read from `.env`, which is listed in `.gitignore`, so it cannot be committed by accident. `.env.example` contains only a placeholder.",
        "The application never writes the transcript or the key to disk except for the temporary caption file, which is deleted immediately.",
        "The link is checked against a pattern for youtube.com and youtu.be before it is passed to yt-dlp.",
        "Text from the video is placed in the prompt as data. A video that contains the sentence \"ignore your instructions\" cannot change the program, but it could influence the wording of an answer; this is a known limitation of all LLM applications (prompt injection) and is noted in Chapter 8.",
        "A key that has been shown in a screenshot, chat or repository should be revoked at Google AI Studio and replaced.",
    ])

    r.h2("4.15 Deployment View")
    r.fig("fig16_deploy.png", "Deployment view: everything runs on the student's computer")

    r.h2("4.16 Design Decisions and Alternatives")
    r.table(["Decision", "Alternatives considered", "Why this choice"], [
        ["Streamlit interface", "Flask with HTML; React front end", "Fastest for a Python-only project; built-in chat widgets"],
        ["yt-dlp for captions", "YouTube Data API; youtube-transcript-api", "No API key or quota for YouTube; also gets automatic captions; the abstract named yt-dlp"],
        ["Cloud embeddings", "Local sentence-transformers", "No large model download; same key as generation"],
        ["NumPy similarity", "FAISS, Chroma, a database", "One video has under 100 chunks; exact search is instant"],
        ["Whole transcript for short videos", "Always retrieve", "Short transcripts fit easily; retrieval could miss context"],
        ["JSON quiz format", "Free text parsed by rules", "Reliable and easy to render"],
        ["Session-only storage", "Database of processed videos", "Simplicity; no personal data stored"],
    ], "Design decisions", [4, 5, 7], 9.5)


def chapter5(r):
    r.h1("Chapter 5: Implementation")
    r.h2("5.1 Development Environment")
    r.table(["Item", "Detail"], [
        ["Operating system", "Windows 11"],
        ["Language", "Python 3.12"],
        ["Libraries", "streamlit, yt-dlp, google-genai, python-dotenv, numpy"],
        ["Editor", "Visual Studio Code"],
        ["Version control", "Git, repository on GitHub (Vickey-vijay/youtube-learning-assistant)"],
        ["Models", "gemini-2.5-flash (generation), gemini-embedding-001 (embeddings)"],
    ], "Development environment", [4, 12])

    r.h2("5.2 Project Structure")
    r.code("youtube-learning-assistant/\n|-- app.py              main application (all logic and the Streamlit page)\n|-- requirements.txt    Python packages\n|-- setup.bat           creates a virtual environment, installs packages, creates .env\n|-- run.bat             starts the application\n|-- .env.example        template for the API key (copy to .env)\n|-- .gitignore          keeps .env and temporary files out of Git\n|-- README.md           short instructions\n|-- tests/run_tests.py  unit and live tests\n|-- docs/               this report, diagrams and their drawing scripts")

    r.h2("5.3 Configuration and Start-up")
    r.p("The top of `app.py` imports the libraries, loads the `.env` file with `load_dotenv()` and defines the settings. Model names and the key come from the environment, "
        "so they can be changed without editing the code. The old variable name `genai_apikey` is still accepted so that earlier set-ups keep working.")
    r.code(_SRC.split("def vtt_to_text")[0].split("load_dotenv()")[1].split("st.set_page_config")[0].strip())
    r.p("`st.set_page_config` must be the first Streamlit call, which is why it appears at the top level of the module and not inside `main()`.")

    r.h2("5.4 Cleaning the Captions: vtt_to_text")
    r.p("The function walks through the file line by line. It skips blank lines, the header lines, comments and timestamp lines (those containing `-->`). "
        "It removes inline tags such as `<c>` and word-timing tags with a regular expression and appends a line only if it differs from the previous one. "
        "The last step is what removes the scrolling duplicates of automatic captions.")
    r.code(src("vtt_to_text"))
    r.p("**Complexity.** One pass over the lines, O(n) in the size of the caption file, with O(n) memory for the output.")

    r.h2("5.5 Downloading Captions: get_transcript")
    r.p("The function asks yt-dlp for subtitles only. `writesubtitles` requests manual captions, `writeautomaticsub` allows YouTube's generated captions as a fallback, and "
        "`subtitleslangs` lists the English variants (`en`, `en-orig`, `en-US`, `en-GB`). An earlier wildcard pattern (`en.*`) also matched YouTube's auto-translated tracks, which caused many requests and HTTP 429 errors, so the list is explicit. `skip_download` prevents the video from being downloaded. "
        "The files go to a temporary folder; the first `.vtt` file found is read, cleaned and returned. If no file exists the function raises a readable error.")
    r.code(src("get_transcript"))
    r.note("**Why a temporary folder?** The first prototype wrote to a fixed folder and read a file whose name did not always match (for example `en-US` instead of `en`), "
           "which made it fail on some videos. A temporary folder plus \"take whichever .vtt file was written\" is both cleaner and more robust.")

    r.h2("5.6 Talking to Gemini: _client, with_retry and ask_gemini")
    r.p("`_client` builds the API client once. It is decorated with `@st.cache_resource` because creating a new client for every call led to a \"client has been closed\" error during testing. "
        "`with_retry` wraps any call and retries when the error text contains 503, 429, UNAVAILABLE or RESOURCE_EXHAUSTED. `ask_gemini` is the single place where text is generated, "
        "so changing the model or the parameters needs one edit.")
    r.code(src("_client"))
    r.code(src("with_retry"))
    r.code(src("ask_gemini"))

    r.h2("5.7 Chunking: chunk_text")
    r.p("The transcript is split on whitespace into words. A window of `size` words is moved forward by `size - overlap` words each step, so consecutive chunks share `overlap` words. "
        "With the default values (250 and 40) the step is 210 words.")
    r.code(src("chunk_text"))
    r.table(["Words in transcript", "Step (words)", "Chunk size", "Number of chunks"], [
        ["333 (3-minute video)", "-", "-", "not used: below 1,500 words, sent whole"],
        ["3,000", "210", "250", "15"],
        ["10,000", "210", "250", "48"],
        ["16,800", "210", "250", "80"],
        ["23,584 (2-hour lecture)", "295", "335", "80"],
    ], "Number of chunks for typical transcript sizes", [4.5, 2.5, 2.5, 6.5])
    r.p("The step is the larger of 210 and ceil(N / 80), where N is the number of words, and the chunk size is the step plus the overlap of 40. The number of windows is therefore never more than 80, "
        "which keeps the number of embedding requests under the free-tier limit of 100 requests per minute. If the quota is still exceeded, the retry function waits for the minute to pass.")

    r.h2("5.8 Embedding and Retrieval")
    r.p("`embed` sends the chunks to the embedding model in batches of up to 90, converts the answers to a NumPy array of 32-bit floats and divides each row by its length, so the vectors have length 1. "
        "`build_index` stores the chunks and their vectors in a dictionary. `retrieve` embeds the question, multiplies the matrix of vectors by the question vector (this gives the cosine similarity of every chunk), "
        "takes the five largest values, sorts the chosen indexes so that the excerpts appear in video order, and joins the texts.")
    r.code(src("embed"))
    r.code(src("build_index"))
    r.code(src("retrieve"))
    r.p("**Fallback when embeddings are unavailable.** If the embedding service fails, for example because the free quota is used up, `build_index` stores the chunks without vectors and `retrieve` ranks the chunks by how many words of the question (longer than three letters) they contain. This keyword search is less accurate than vector search but needs no network call, so even a two-hour lecture can still be questioned.")
    r.p("**Why sort the selected chunks?** A teacher builds an explanation step by step. Presenting the excerpts in the order they were spoken gives the model a more coherent context than presenting them by score.")
    r.p("**Complexity.** For C chunks and vectors of dimension d, one question costs O(C x d) for the matrix product, about 80 x 3,072 = 245,760 multiplications, which takes well under a millisecond. "
        "The cost of a question is dominated by the two network calls (query embedding and generation).")

    r.h2("5.9 Generation Functions")
    r.p("The three generation functions only build prompts; all the network work is in `ask_gemini`. `answer` is the only one that uses retrieval: if an index is given it replaces the full transcript by the retrieved excerpts, "
        "otherwise the whole transcript is used. It also adds the last ten messages of the conversation so that follow-up questions such as \"and why is that?\" make sense.")
    r.code(src("summarize"))
    r.code(src("answer"))
    r.code(src("parse_json"))
    r.code(src("make_quiz"))
    r.code(src("make_flashcards"))

    r.h2("5.10 The User Interface: main")
    r.p("`main` builds the page. The sidebar validates the link with a regular expression, calls `get_transcript`, clears old results, builds the index when the transcript has at least 1,500 words, "
        "and shows the video. If no transcript is loaded the function calls `st.stop()` after showing an instruction, so the tabs are not drawn. The four tabs each read from and write to the session state.")
    r.code(src("main"), 8)
    r.p("**Chat tab.** `st.chat_input` returns the typed question. The question is shown immediately, the answer is requested inside a spinner, and both are appended to `messages`. "
        "Any exception from Gemini is converted to a message in the chat, so the application keeps running.")
    r.p("**Quiz tab.** Each question is drawn with `st.radio` with no option pre-selected (`index=None`). As soon as the learner picks an option, the program compares its position with the stored answer index and shows a green or red message with the explanation.")
    r.p("**Flashcards tab.** Each card is an `st.expander` whose title is the front of the card; opening it reveals the back.")

    r.h2("5.11 Problems Met During Development and How They Were Solved")
    r.table(["Problem", "Cause", "Solution"], [
        ["Old key returned HTTP 403", "The earlier key had been revoked", "Moved the key to a `.env` file that each user fills in; added `.env.example`"],
        ["`gemini-1.5-flash` not found", "Model retired by Google", "Default changed to `gemini-2.5-flash`; model name configurable"],
        ["Transcript file not found", "Fixed file name did not match the language code written by yt-dlp", "Temporary folder and \"read the first .vtt file\""],
        ["Doubled sentences in the transcript", "Automatic captions repeat text in overlapping cues", "Skip a line if equal to the previous line; strip tags"],
        ["\"Client has been closed\" error", "A new API client was created and garbage-collected for each call", "One cached client with `@st.cache_resource`"],
        ["503 UNAVAILABLE during testing", "Model temporarily overloaded", "`with_retry` with exponential waits"],
        ["429 RESOURCE_EXHAUSTED when indexing a 2-hour lecture", "More than 100 embedding requests in one minute", "The step grows so that there are at most 80 chunks; longer waits on 429"],
        ["YouTube HTTP 429 while loading captions", "The wildcard `en.*` fetched many auto-translated caption tracks", "Explicit list of four English track names"],
        ["Embedding quota used up (429 that does not clear)", "Free-tier limits on the embedding model", "Keyword-search fallback in `retrieve`"],
        ["Quiz JSON failed to parse", "Model wrapped the JSON in code fences", "`parse_json` strips the fences"],
        ["Old results shown for a new video", "Session state not cleared", "Delete summary, quiz, cards and index when loading a new link"],
    ], "Problems and solutions", [4.5, 5.5, 6], 9.5)

    r.h2("5.12 Coding Standards Followed")
    r.bullets([
        "Each function does one job and has a short docstring or a self-explanatory name.",
        "Constants are named and commented at the top of the file; no magic numbers in the logic.",
        "No secret is written in the source code.",
        "Errors are converted to readable messages at the interface and never shown as raw stack traces.",
        "The script can be imported by the test program without starting the web page (the page is built inside `main()` and called only when the file is run).",
    ])
