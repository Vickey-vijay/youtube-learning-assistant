# YouTube Learning Assistant

Paste a YouTube link and learn from the video: get a summary, chat with the video, take a quiz and revise with flashcards.

## How it works
1. `yt-dlp` downloads the video's English captions (manual or auto-generated) and they are cleaned to plain text.
2. Long transcripts are split into overlapping chunks, embedded with the Gemini embedding model, and for each question only the 5 most similar chunks are sent to Gemini (retrieval augmented generation). Short videos are sent whole.
3. The Gemini API writes the summary, answers your questions, and creates the quiz and flashcards.

UI: Streamlit. Language: Python 3.10+.

## Run it
1. Install Python 3.10 or newer.
2. Double-click `setup.bat` (creates a virtual env, installs packages, creates `.env`).
3. Open `.env` and set `GEMINI_API_KEY` (free key: https://aistudio.google.com/apikey).
4. Double-click `run.bat` and open http://localhost:8501.

Manual: `pip install -r requirements.txt`, copy `.env.example` to `.env`, then `streamlit run app.py`.

## Tests
`python tests/run_tests.py` (unit tests always; live tests when a key is set).

## Documentation
Full project report (70+ pages, with diagrams): [docs/YouTube_Learning_Assistant_Report.pdf](docs/YouTube_Learning_Assistant_Report.pdf) (Word version: `docs/YouTube_Learning_Assistant_Report.docx`).
Diagrams are drawn by `docs/make_diagrams.py` and the report is built by `docs/build_report.py`.

## Notes
- Works only for public videos that have English captions.
- Change models with `GEMINI_MODEL` / `GEMINI_EMBED_MODEL` in `.env`.
- Never commit `.env`.
