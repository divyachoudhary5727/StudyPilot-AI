# 📚 StudyPilot AI

Turn your study notes into a summary, flashcards, and a quiz in seconds.

**Live demo:** (https://studypilot-ai-app.streamlit.app/)

![StudyPilot AI dashboard](screenshots/dashboard_upload.png)

## The Problem

Students spend hours rewriting notes, making flashcards, and creating practice questions by hand. StudyPilot AI automates this: upload your notes, and get ready-to-use study material instantly.

**Who it's for:** school and college students preparing for exams.

## Features

- **Upload or paste notes:** supports PDF, TXT, or pasted text
- **Summary:** bullet-point summary with 5 key terms
- **Flashcards:** choose 3 to 15 cards, flip through them in expandable cards, and download as CSV
- **Quiz:** choose 3 to 10 multiple-choice questions, check your answers, see your score and explanations
- **Download options:** save the summary as a text file and flashcards as CSV
- **Error handling:** friendly messages for API failures, scanned PDFs with no text, and malformed AI replies

## Screenshots

**Summary**

![Summary](screenshots/summary.png)

**Flashcards**

![Flashcards](screenshots/flashcards.png)

**Quiz**

![Quiz](screenshots/quiz.png)
![Quiz Score](screenshots/quiz_Score.png)


## Tech Stack

- Python
- Streamlit (UI)
- OpenAI-compatible API via NVIDIA (LLM)
- pypdf (PDF text extraction)

## How It Works

1. The app reads text from the uploaded file or pasted notes (first 15,000 characters).
2. It sends a task-specific prompt to the LLM for the summary, flashcards, or quiz.
3. Flashcards and quiz are requested as JSON, parsed, and displayed in an interactive UI.
4. Results are stored in `st.session_state`, so switching tabs doesn't lose them.

## Run Locally

1. Clone the repo:
   ```
   git clone https://github.com/divyachoudhary5727/StudyPilot-AI
   cd StudyPilot-AI
   ```

2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

3. Get a free API key from [build.nvidia.com](https://build.nvidia.com), then create `.streamlit/secrets.toml`:
   ```toml
   NVIDIA_API_KEY = "nvapi-your-key-here"
   ```

4. Run the app:
   ```
   streamlit run StudyPilot.py
   ```

## Project Structure

```
studypilot-ai/
├── StudyPilot.py        # Main Streamlit app
├── requirements.txt     # Dependencies
├── .gitignore           # Keeps secrets out of Git
├── README.md
├── screenshots/         # App screenshots 
└── .streamlit/
    └── secrets.toml     # API key 
```

## Limitations

- Scanned (image-only) PDFs are not supported, since there's no OCR.
- Very long documents are truncated to the first 15,000 characters.
- Output quality depends on the LLM and the quality of the input notes.

## Future Improvements

- OCR support for scanned PDFs
- Difficulty levels for quiz questions
- Export the quiz and results as PDF
- Save study history across sessions

## Author

**Divya Choudhary**
[LinkedIn](https://www.linkedin.com/in/divya-choudhary-bb411434a/) | [GitHub](https://github.com/divyachoudhary5727)
