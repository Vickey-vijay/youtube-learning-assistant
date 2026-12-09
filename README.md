# YouTube Learning Assistant

Paste a YouTube link, get an AI summary, and chat with the video.

**How it works:** `yt-dlp` fetches the video's English subtitles (manual or auto-generated), they are cleaned to plain text, and the Gemini API produces the summary and answers your questions. UI built with Streamlit.

## Run it
1. Install Python 3.10+.
2. Double-click `setup.bat` (creates a virtual env, installs packages, creates `.env`).
3. Open `.env` and set `GEMINI_API_KEY` (free key: https://aistudio.google.com/apikey).
4. Double-click `run.bat` and open http://localhost:8501.

Manual: `pip install -r requirements.txt`, then `streamlit run app.py`.

## Notes
- Works only for videos that have English captions.
- Change the model with `GEMINI_MODEL` in `.env` (default `gemini-2.5-flash`).
- Never commit `.env`.
