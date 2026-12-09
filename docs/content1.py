"""Front matter and chapters 1 to 3."""
from docx.enum.text import WD_ALIGN_PARAGRAPH

TITLE = "AI-Powered YouTube Learning Assistant: Chat, Quiz and Flashcards from Any Video"


def front(r):
    c = r.center
    c("[College Name]", 16, True)
    c("[Department / School Name]", 13)
    c("[University / Affiliation, City]", 13, space=40)
    c("PROJECT REPORT", 20, True, space=24)
    c("on", 12, italic=True)
    c(TITLE, 18, True, space=40)
    c("Submitted by", 12, italic=True)
    c("[Student Name]", 14, True)
    c("[Roll Number / Registration ID]", 12)
    c("[Programme, Year and Semester]", 12, space=30)
    c("Under the guidance of", 12, italic=True)
    c("[Supervisor Name, Designation]", 14, True, space=40)
    c("[Month, Year]", 12)

    # certificate
    r.page_break()
    c("CERTIFICATE", 16, True, space=18)
    r.p("This is to certify that the project report titled \"" + TITLE + "\" is a bonafide record of the work carried out by [Student Name] "
        "(Roll Number [Roll Number]) under my guidance and supervision, in partial fulfilment of the requirements for the award of the degree of "
        "[Degree Name] at [College Name]. The work embodied in this report has not been submitted to any other institution for the award of any degree or diploma.")
    r.p("Place: ______________            Date: ______________")
    r.p("Signature of the Supervisor: ____________________", align=WD_ALIGN_PARAGRAPH.RIGHT)
    r.p("Signature of the Head of Department: ____________________", align=WD_ALIGN_PARAGRAPH.RIGHT)

    # declaration
    r.page_break()
    c("DECLARATION", 16, True, space=18)
    r.p("I hereby declare that this project report titled \"" + TITLE + "\" is my own work, carried out under the guidance of [Supervisor Name]. "
        "Wherever I have used material from other sources (books, papers, websites, documentation or software libraries), it has been acknowledged "
        "in the text and listed in the references. I further declare that the source code that accompanies this report has been written, tested and "
        "documented by me, using the open-source libraries and public APIs named in the report.")
    r.p("Place: ______________            Date: ______________")
    r.p("[Student Name]", align=WD_ALIGN_PARAGRAPH.RIGHT)

    # acknowledgement
    r.page_break()
    c("ACKNOWLEDGEMENT", 16, True, space=18)
    r.p("I would like to thank my supervisor, [Supervisor Name], for the guidance, patience and timely feedback that shaped this project. "
        "I am grateful to the faculty and the Department of [Department Name] for the laboratory and library facilities. I also thank the "
        "open-source community behind Python, Streamlit, yt-dlp and NumPy, and Google for making the Gemini API available to students, because this "
        "project stands on their work. Finally, I thank my family and friends for their constant encouragement.")
    r.p("[Student Name]", align=WD_ALIGN_PARAGRAPH.RIGHT)

    # abstract
    r.page_break()
    c("ABSTRACT", 16, True, space=18)
    r.p("Learning from YouTube is now common, yet a video is a poor study object. It has no index, no summary and no way to ask a question, and nothing "
        "tests whether the viewer understood it. This project presents the YouTube Learning Assistant, a web application that turns any public YouTube "
        "video that has English captions into an interactive study space. The user pastes a video link. The application downloads the captions with the "
        "yt-dlp library, cleans them into a plain transcript, and then uses the Google Gemini API to produce a bulleted summary, to answer the user's "
        "questions in a chat, to generate a multiple choice quiz with explanations, and to generate flashcards for revision.")
    r.p("Because a long lecture can contain tens of thousands of words, the application does not send the whole transcript with every question. "
        "Instead it splits the transcript into overlapping chunks, converts each chunk into an embedding vector with the Gemini embedding model, "
        "and, for every question, retrieves only the five chunks that are most similar to the question using cosine similarity. This retrieval "
        "augmented generation (RAG) design keeps answers grounded in the video and keeps the number of tokens sent to the model small. Short videos "
        "are sent whole. The application is written in Python with a Streamlit user interface, handles temporary API errors with an automatic retry, and "
        "runs on a student's own computer with the student's own free API key, so there is no server or subscription cost.")
    r.p("The system was tested with unit tests for the text-processing functions and with live tests on videos of different lengths. "
        "The report documents the requirements, architecture, design, implementation, testing, installation and limitations, and lists future improvements "
        "such as a speech-to-text fallback for videos without captions.")
    r.p("**Keywords:** large language models, retrieval augmented generation, embeddings, Gemini API, YouTube transcripts, Streamlit, educational technology.")


def chapter1(r):
    r.h1("Chapter 1: Introduction")
    r.h2("1.1 Background")
    r.p("Video has become one of the main ways in which students learn. Universities publish recorded lectures, professionals share conference talks, "
        "and independent teachers explain everything from calculus to cooking in tutorials of ten minutes to three hours. A student who has an exam in "
        "two days no longer opens a textbook first; the student opens YouTube. The material is free, it is explained by people who are often better at "
        "teaching than the textbook author, and it can be watched at any time.")
    r.p("A video, however, is a linear medium. To find the one minute in which the teacher explains why a hash table resizes, a learner must drag the "
        "progress bar back and forth. When a doubt appears in the middle of the lecture there is nobody to ask. When the video ends there is no summary "
        "to review and no test to confirm that the ideas were understood. Research on learning shows that retrieval practice, that is, trying to recall "
        "information instead of re-reading it, is one of the most effective ways of making knowledge last [6]. Passive watching gives none of this.")
    r.p("Large language models (LLMs) offer a way out. A model such as Google's Gemini can read a long text and answer questions about it in natural "
        "language, summarise it, and write quiz questions from it. What the model cannot do directly is watch a video. The spoken words must first be "
        "converted into text, and the text must be prepared in a way that the model can use effectively and cheaply. This project builds that bridge.")

    r.h2("1.2 Motivation")
    r.bullets([
        "**Time.** Students often have more videos on their list than hours in the week. A five-bullet summary lets them decide what deserves a full watch.",
        "**Understanding.** A chat window that answers from the video's own words lets the learner clear a doubt immediately instead of searching the web and landing on an unrelated explanation.",
        "**Retention.** Quizzes and flashcards turn the video into practice material, which supports retrieval practice.",
        "**Cost.** Many existing tools hide these features behind a monthly subscription. A tool that runs locally with a free API key is affordable for every student.",
    ])

    r.h2("1.3 Problem Statement")
    r.p("Design and implement a web application that accepts the link of a public YouTube video, obtains a clean transcript of its spoken content, and "
        "uses the Gemini API to (a) summarise the video, (b) let the user chat with the video and receive answers grounded in the transcript, "
        "(c) generate multiple choice quizzes with explanations and (d) generate flashcards, while keeping the number of tokens sent to the model small "
        "enough that the application works on long videos and within the free quota of a student account.")

    r.h2("1.4 Objectives")
    r.numbered([
        "To accept a YouTube video link and obtain the spoken content of the video as a clean transcript.",
        "To use the Gemini API so that the user can chat with the video and get answers grounded in the transcript.",
        "To generate a quiz (multiple choice questions with answers and explanations) from the video content.",
        "To generate flashcards (question and answer pairs) from the key concepts of the video.",
        "To provide a short summary of the video so the user can decide what to study first.",
        "To build a simple interface that a student can use without any technical set-up beyond installing Python and adding an API key.",
        "To keep API usage low by splitting the transcript into chunks and retrieving only the relevant chunks for each question.",
    ])

    r.h2("1.5 Scope and Limitations")
    r.p("**In scope.** The application works with public YouTube videos that have English captions, either uploaded by the creator or generated automatically by YouTube. "
        "It extracts the captions, cleans them, splits long transcripts into chunks, retrieves relevant chunks for each question, and uses Gemini to generate "
        "the summary, chat answers, quiz and flashcards. Session data is kept in the browser session of the running application.")
    r.p("**Out of scope.** The application does not download or redistribute the video itself. It does not support private, age-restricted or live videos, "
        "does not analyse visual content that is not spoken (slides, diagrams, code on screen), and has no user accounts. In the implemented version "
        "a video without captions is rejected with a clear message; a speech-to-text fallback (for example with Whisper [3]) is proposed as future work "
        "in Chapter 8. The quality of the output depends on the quality of the captions and on the availability of the Gemini API, which is stated as a limitation of this work.")

    r.h2("1.6 Methodology")
    r.p("The project followed an iterative approach. A first prototype used the old Gemini Flash model and sent the whole transcript to the model "
        "for every question. This worked for a three-minute video but not for long lectures, which motivated the chunking and retrieval design. "
        "The work was then divided into the following stages.")
    r.table(["Stage", "Work done", "Outcome"], [
        ["1", "Study of the problem, existing tools and the Gemini API", "Requirements and technology choice"],
        ["2", "Transcript extraction with yt-dlp and cleaning of the WebVTT file", "Plain-text transcript function"],
        ["3", "Prompt design for summary and chat", "Working chat with whole-transcript prompts"],
        ["4", "Chunking, embedding and cosine-similarity retrieval", "Scalable question answering for long videos"],
        ["5", "Quiz and flashcard generation as structured JSON", "Two new study tabs"],
        ["6", "Retry logic, input validation and error messages", "Robust behaviour on bad input and API errors"],
        ["7", "Unit and live testing", "Test report in Chapter 6"],
        ["8", "Documentation, packaging and publishing the source code", "This report and the GitHub repository"],
    ], "Stages of the project", [1.5, 8.5, 6])

    r.h2("1.7 Organisation of the Report")
    r.table(["Chapter", "Content"], [
        ["1", "Introduction: background, problem, objectives, scope and methodology"],
        ["2", "Literature survey and technology background"],
        ["3", "Requirement analysis and feasibility study"],
        ["4", "System design: architecture, data flow, modules, state, prompts and interface"],
        ["5", "Implementation: environment, code walkthrough, algorithms and error handling"],
        ["6", "Testing: strategy, unit tests, live tests, results and analysis"],
        ["7", "User manual: installation, configuration, usage and troubleshooting"],
        ["8", "Results, limitations and future work"],
        ["9", "Conclusion"],
        ["Appendices", "Complete source code, set-up files, prompts, library reference and frequently asked questions"],
    ], "Organisation of the report", [3, 13])


def chapter2(r):
    r.h1("Chapter 2: Literature Survey and Technology Background")
    r.p("This chapter explains the ideas and tools on which the application is built. Each section ends with a note on how the idea is used in the project.")

    r.h2("2.1 Large Language Models and the Transformer")
    r.p("Modern LLMs are based on the Transformer architecture introduced by Vaswani and colleagues [1]. The key idea is self-attention: when the model "
        "reads a word it can weigh every other word of the input, however far away, to decide what the word means in context. Stacked attention layers "
        "trained on very large text collections give the model the ability to continue text in a way that follows instructions, answer questions, "
        "summarise and write in a requested format.")
    r.p("The Gemini family from Google [4] consists of multimodal models that accept text, images, audio and video. This project uses only the text "
        "capability of a fast, low-cost member of the family, `gemini-2.5-flash`, together with the `gemini-embedding-001` model for embeddings. "
        "The model name is read from the configuration, so it can be replaced when Google releases a newer model.")
    r.p("**Use in the project:** every generated output (summary, answer, quiz, flashcards) is produced by a Gemini model that receives the video transcript, or the relevant part of it, inside the prompt.")

    r.h2("2.2 The Context Window and Why Long Videos Are a Problem")
    r.p("An LLM can read only a limited amount of text per request, called its context window. Even when the window is large, three practical problems remain. "
        "First, cost and latency grow with the number of tokens sent. Second, free-tier accounts have a quota on tokens and requests per minute. Third, "
        "models tend to pay less attention to information buried in the middle of a very long prompt. A two-hour lecture can contain more than twenty thousand "
        "words, so sending it whole with every question is wasteful and fragile.")
    r.table(["Video length", "Approx. words spoken", "Approx. tokens", "Sent whole for every question?"], [
        ["3 minutes", "400", "550", "Acceptable"],
        ["20 minutes", "2,800", "3,800", "Wasteful"],
        ["1 hour", "9,000", "12,000", "Wasteful, slow"],
        ["2 hours", "20,000 and more", "27,000 and more", "Not practical on a free quota"],
    ], "Why sending the whole transcript does not scale (typical speaking rate of about 150 words per minute)", [3, 4, 4, 5])

    r.h2("2.3 Retrieval Augmented Generation")
    r.p("Lewis and colleagues proposed retrieval augmented generation (RAG) [2] as a way to give a language model access to knowledge that is not in "
        "its parameters. The documents are split into passages and indexed. When a question arrives, the system retrieves the passages most "
        "relevant to it and places only those passages in the prompt. The model then answers from the supplied evidence. RAG has three benefits for this project: the prompt "
        "stays short, the answer is grounded in the video instead of the model's memory, and the same approach works for a ten-minute and a ten-hour video.")
    r.p("**Use in the project:** the transcript is the document collection. Each chunk is a passage. The five best chunks are retrieved for each chat question.")

    r.h2("2.4 Text Embeddings and Cosine Similarity")
    r.p("An embedding model converts a piece of text into a vector of numbers, so that texts with similar meaning are close together in the vector space. "
        "Sentence-BERT [5] popularised this idea for sentences. The Gemini embedding model used here returns a vector of 3,072 numbers for each input. "
        "To measure how close two vectors a and b are, the application uses cosine similarity:")
    r.code("cos(a, b) = (a . b) / (|a| x |b|)")
    r.p("The value is 1 when the vectors point in exactly the same direction and close to 0 when they are unrelated. If every vector is first divided by its "
        "length (normalised), the cosine similarity is simply the dot product a . b, which NumPy computes for all chunks at once with one matrix multiplication. "
        "This is exactly how the function `retrieve` is implemented. For the few hundred vectors of a single video no vector database is needed; an array in memory is enough. "
        "Large-scale systems use libraries such as FAISS [7] when the collection has millions of vectors.")
    r.fig("fig07_chunks.png", "Chunking the transcript into overlapping windows")

    r.h2("2.5 Speech, Captions and the WebVTT Format")
    r.p("The spoken words of a YouTube video reach the application as captions. YouTube offers two kinds: manual captions uploaded by the creator, which are usually accurate, and "
        "automatic captions generated by YouTube's speech recognition, which are available for a very large number of videos but may contain errors in names and technical terms. "
        "Captions are delivered in several formats; this project requests WebVTT (`.vtt`), a simple text format in which each caption is a time range followed by text. "
        "Automatic captions repeat words in successive cues so that the text appears to scroll on screen, which means the raw file contains many duplicated lines that must be removed.")
    r.code("WEBVTT\nKind: captions\nLanguage: en\n\n00:00:00.400 --> 00:00:03.300\nthe more you open your life up for display\n\n00:00:03.466 --> 00:00:06.666\nthe more people find a way to drag you down")
    r.p("When a video has no captions at all, the usual fallback is automatic speech recognition. Whisper [3] is a widely used open model for this. "
        "It is not part of the implemented version because it requires downloading the audio and a heavy model; it is discussed as future work.")
    r.fig("fig06_vtt.png", "Cleaning a caption file into plain text")

    r.h2("2.6 yt-dlp")
    r.p("`yt-dlp` is an actively maintained open-source command-line program and Python library for extracting information and media from video sites. "
        "It can fetch the list of subtitle tracks of a video, choose manual or automatic captions, and write them to disk without downloading the video. "
        "Because YouTube changes its pages often, yt-dlp is updated frequently, and a user whose extraction suddenly fails should first upgrade it with `pip install -U yt-dlp`. "
        "The project uses only the subtitle options (`writesubtitles`, `writeautomaticsub`, `subtitleslangs`, `skip_download`).")

    r.h2("2.7 Streamlit")
    r.p("Streamlit is an open-source Python framework for building data and machine-learning web applications without writing HTML, CSS or JavaScript. "
        "A Streamlit script is run from top to bottom every time the user interacts with a widget, and values that must survive between runs are stored in "
        "`st.session_state`. Widgets such as `st.text_input`, `st.button`, `st.tabs`, `st.chat_input`, `st.chat_message`, `st.radio` and `st.expander` "
        "cover everything this application needs. The `@st.cache_resource` decorator is used to create the API client once and reuse it.")

    r.h2("2.8 Active Recall, Quizzes and Flashcards")
    r.p("Karpicke and Roediger showed that practising retrieval produces better long-term retention than repeated study [6]. Multiple choice questions with explanations "
        "and flashcards are two simple forms of retrieval practice. A quiz tells the learner what they do not yet know, while flashcards support repeated, spaced revision. "
        "Generating them automatically from a transcript removes the effort that stops most students from creating study material for themselves.")

    r.h2("2.9 Existing Tools and the Gap")
    r.table(["Tool type", "What it offers", "Limitation for a student"], [
        ["Built-in YouTube transcript panel", "Shows the captions with timestamps", "No summary, no questions, no quiz"],
        ["Browser extensions that summarise videos", "One-click summary", "Usually a single summary; paid plans for more; data goes to a third party"],
        ["General chatbots (paste a transcript by hand)", "Flexible questions", "Manual copy and paste; long transcripts are cut off; no quiz or flashcards by default"],
        ["Commercial study platforms", "Notes, quizzes, flashcards", "Subscription cost; closed source"],
        ["This project", "Link in, summary, chat, quiz and flashcards out; runs locally", "Needs captions; needs an API key"],
    ], "Comparison with existing approaches", [4.5, 5.5, 6])
    r.p("The gap addressed by this project is a free, open and simple application that combines transcript extraction, retrieval-based question answering and study-material generation in one place, under the control of the student.")

    r.h2("2.10 Summary of Technology Choices")
    r.table(["Need", "Choice", "Reason"], [
        ["Language", "Python 3.12", "Rich libraries for AI and web; familiar to students"],
        ["User interface", "Streamlit", "Pure Python, built-in chat and tab widgets, no front-end code"],
        ["Transcript", "yt-dlp", "Maintained, supports manual and automatic captions, no video download"],
        ["Generation", "Gemini 2.5 Flash", "Fast, low cost, free tier available"],
        ["Embeddings", "gemini-embedding-001", "Same provider and key as generation"],
        ["Similarity search", "NumPy dot product", "Simple, exact, sufficient for one video"],
        ["Configuration", "python-dotenv and a .env file", "Keeps the API key out of the source code"],
        ["Source control", "Git and GitHub", "Standard way to share and version the code"],
    ], "Technology choices", [3.5, 4.5, 8])


def chapter3(r):
    r.h1("Chapter 3: Requirement Analysis and Feasibility")
    r.h2("3.1 Stakeholders")
    r.table(["Stakeholder", "Interest"], [
        ["Student (primary user)", "Understand a video quickly, ask doubts, revise before an exam"],
        ["Teacher or mentor", "Recommend a free tool to students; check that answers stay faithful to the video"],
        ["Developer or maintainer", "Understand, run and extend the code easily"],
        ["Evaluator or examiner", "Verify that the application meets the stated objectives and is documented"],
    ], "Stakeholders", [5, 11])

    r.h2("3.2 Functional Requirements")
    r.table(["ID", "Requirement", "Priority"], [
        ["FR1", "The system shall accept a YouTube link (youtube.com or youtu.be) from the user.", "High"],
        ["FR2", "The system shall reject input that is not a YouTube link and tell the user why.", "High"],
        ["FR3", "The system shall obtain English captions (manual or automatic) without downloading the video.", "High"],
        ["FR4", "The system shall convert the caption file to clean plain text with timestamps, tags and duplicate lines removed.", "High"],
        ["FR5", "The system shall show an embedded player of the loaded video.", "Low"],
        ["FR6", "The system shall produce a bulleted summary of the video.", "High"],
        ["FR7", "The system shall let the user ask questions and shall answer them using the transcript.", "High"],
        ["FR8", "The system shall remember the earlier turns of the conversation and use the last ten messages as context.", "Medium"],
        ["FR9", "For long transcripts the system shall split the text into chunks, embed them, and send only the top five relevant chunks with each question.", "High"],
        ["FR10", "The system shall generate a five-question multiple choice quiz with four options, the correct answer and an explanation, and give instant feedback.", "High"],
        ["FR11", "The system shall generate eight flashcards, each with a front and a back.", "High"],
        ["FR12", "The system shall show the full transcript on request.", "Medium"],
        ["FR13", "The system shall retry automatically when the API reports a temporary error.", "Medium"],
        ["FR14", "The system shall show readable error messages instead of crashing.", "High"],
        ["FR15", "The system shall read the API key from a configuration file, not from the source code.", "High"],
    ], "Functional requirements", [1.5, 12, 2.5], 9.5)

    r.h2("3.3 Non-Functional Requirements")
    r.table(["Attribute", "Requirement"], [
        ["Usability", "A new user shall be able to load a video and get a summary in no more than three actions (paste link, press Load, open Summary)."],
        ["Performance", "Transcript extraction for a typical video shall finish in under 10 seconds on a normal connection; a chat answer shall appear in under 20 seconds."],
        ["Scalability", "The design shall handle transcripts of 25,000 words or more by limiting the number of chunks to 80."],
        ["Reliability", "Temporary API errors (503, 429) shall be retried up to five times with increasing waits."],
        ["Security", "The API key shall never be committed to version control; the application shall not store user data on a server."],
        ["Portability", "The application shall run on Windows, macOS and Linux with Python 3.10 or newer."],
        ["Maintainability", "The code shall be in one readable file with short functions and comments; the model names shall be configurable."],
        ["Cost", "The application shall be usable with a free Gemini API key."],
        ["Privacy", "Transcript text is sent only to the Gemini API; nothing is sent to any other third party."],
    ], "Non-functional requirements", [3.5, 12.5], 9.5)

    r.h2("3.4 Hardware and Software Requirements")
    r.table(["Item", "Minimum", "Recommended"], [
        ["Processor", "Dual-core 1.6 GHz", "Quad-core 2.5 GHz"],
        ["Memory", "4 GB", "8 GB"],
        ["Disk space", "500 MB (Python packages)", "1 GB"],
        ["Network", "Stable internet connection", "Broadband"],
        ["Operating system", "Windows 10, macOS 12 or Ubuntu 20.04", "Windows 11, latest macOS or Ubuntu"],
        ["Python", "3.10", "3.12"],
        ["Browser", "Any current browser (Chrome, Edge, Firefox, Safari)", "Chrome or Edge"],
        ["Python packages", "streamlit, yt-dlp, google-genai, python-dotenv, numpy", "Latest versions"],
        ["Account", "Free Google AI Studio account for an API key", "Same"],
    ], "Hardware and software requirements", [3.5, 6.5, 6])

    r.h2("3.5 Use Cases")
    r.fig("fig04_usecase.png", "Use case diagram")
    r.table(["Use case", "Actor", "Main flow", "Alternative flow"], [
        ["UC1 Load video", "Student", "Paste link, press Load video; the system fetches the transcript and prepares the index", "Invalid link: error shown. No captions: error shown."],
        ["UC2 Read summary", "Student", "Open the Summary tab; the system shows a bulleted summary", "Gemini unavailable: error shown after retries"],
        ["UC3 Chat", "Student", "Type a question; the system retrieves chunks and shows the answer", "Empty question is ignored"],
        ["UC4 Take quiz", "Student", "Press Generate quiz; choose an option per question and read the feedback", "Invalid JSON from the model: message shown, press the button again"],
        ["UC5 Revise flashcards", "Student", "Press Generate flashcards; open each card to see the answer", "Same as UC4"],
        ["UC6 Load another video", "Student", "Enter a new link and press Load video; old summary, quiz, cards and chat are cleared", "-"],
    ], "Use case descriptions", [3, 2, 6.5, 4.5], 9)

    r.h2("3.6 Feasibility Study")
    r.h3("3.6.1 Technical feasibility")
    r.p("Every component is available as a mature open-source library or a public API with Python support. The three technical risks were identified early: "
        "(i) YouTube may change its pages and break extraction, which is reduced by using the actively maintained yt-dlp; (ii) the model may return text instead of strict JSON for the quiz, "
        "which is handled by asking for JSON only and by stripping code fences before parsing; (iii) a free quota can be exhausted, which is handled by limiting the chunk count and retrying. "
        "A working prototype confirmed that all steps can be completed on an ordinary laptop.")
    r.h3("3.6.2 Economic feasibility")
    r.p("There is no licence cost: Python, Streamlit, yt-dlp, NumPy and python-dotenv are free. Gemini offers a free tier sufficient for personal study. "
        "Because the application runs on the student's computer there is no hosting cost. Paid usage, if ever needed, is billed per token, and the retrieval design reduces the tokens per question.")
    r.h3("3.6.3 Operational feasibility")
    r.p("Installation is automated by two batch files (`setup.bat` and `run.bat`) and the interface contains one text box, one button and four tabs. "
        "A student who can install Python can run the system.")
    r.h3("3.6.4 Legal and ethical considerations")
    r.p("The application does not download or store the video, only the publicly available captions, and the transcript is held in memory for the session. "
        "Users should respect YouTube's Terms of Service and the creator's rights, and should use the output for personal study. Generated summaries and answers "
        "can contain mistakes, so the learner should treat them as aids and not as a replacement for the source.")

    r.h2("3.7 Risk Analysis")
    r.table(["Risk", "Likelihood", "Impact", "Mitigation"], [
        ["YouTube changes break extraction", "Medium", "High", "Use yt-dlp; document `pip install -U yt-dlp`"],
        ["Video has no English captions", "Medium", "Medium", "Clear error message; Whisper fallback listed as future work"],
        ["Free API quota exhausted (429)", "Medium", "Medium", "Limit chunks to 80; retry with long waits; configurable model"],
        ["Model overloaded (503)", "Medium", "Low", "Automatic retry with increasing waits"],
        ["Model returns malformed JSON", "Low", "Low", "Strip code fences; show message; user can retry"],
        ["API key leaked through the repository", "Low", "High", "`.env` is in `.gitignore`; `.env.example` has a placeholder only"],
        ["Hallucinated answers", "Medium", "Medium", "Prompt tells the model to rely on the transcript and to say when it is not covered"],
    ], "Risk analysis", [4.5, 2.2, 2, 7.3], 9.5)
