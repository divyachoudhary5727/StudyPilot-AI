import csv
import io
import json

import streamlit as st
from openai import OpenAI
from pypdf import PdfReader

# Use the model ID that worked for you when you tested your key
MODEL = "nvidia/nemotron-3.5-super-vl-120b-a12b"
MAX_CHARS = 15000

st.set_page_config(page_title="StudyPilot AI", page_icon="📚", layout="wide")
st.title("📚 StudyPilot AI")
st.caption("Turn your notes into a summary, flashcards and a quiz.")

# ---------- API key (from Streamlit secrets, never hardcoded) ----------
try:
    api_key = st.secrets["NVIDIA_API_KEY"]
except Exception:
    st.error(
        "API key not found. Add `NVIDIA_API_KEY = \"nvapi-...\"` to "
        "`.streamlit/secrets.toml` (or to Secrets on Streamlit Cloud)."
    )
    st.stop()

client = OpenAI(base_url="https://integrate.api.nvidia.com/v1", api_key=api_key)


# ---------- Helpers ----------
def ask_llm(prompt: str, max_tokens: int = 4096):
    """Returns the model's reply, or None if the API call fails."""
    try:
        resp = client.chat.completions.create(
            model=MODEL,
            max_tokens=max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.choices[0].message.content
    except Exception as e:
        st.error(f"AI request failed: {e}")
        return None


def read_pdf(file) -> str:
    reader = PdfReader(file)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def parse_json(text: str):
    """Pull the JSON list out of the reply, even if the model adds extra text."""
    start, end = text.find("["), text.rfind("]")
    if start == -1 or end == -1:
        raise ValueError("No JSON list found")
    return json.loads(text[start : end + 1])


def cards_to_csv(cards) -> str:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["Question", "Answer"])
    for c in cards:
        writer.writerow([c["q"], c["a"]])
    return buf.getvalue()


# ---------- Input ----------
with st.sidebar:
    st.header("Your material")
    uploaded = st.file_uploader("Upload PDF or TXT", type=["pdf", "txt"])
    pasted = st.text_area("...or paste notes", height=200)
    n_cards = st.slider("Flashcards", 3, 15, 8)
    n_quiz = st.slider("Quiz questions", 3, 10, 5)

text = ""
if uploaded:
    if uploaded.name.lower().endswith(".pdf"):
        text = read_pdf(uploaded)
    else:
        text = uploaded.read().decode("utf-8", "ignore")
elif pasted:
    text = pasted

text = text.strip()

if not text:
    if uploaded:
        st.warning(
            "No readable text found. If this is a scanned PDF (images), "
            "try a text-based PDF or paste the notes instead."
        )
    else:
        st.info("Upload a file or paste some notes in the sidebar to begin.")
    st.stop()

if len(text) > MAX_CHARS:
    st.warning(f"Your material is long, so only the first {MAX_CHARS:,} characters are used.")
    text = text[:MAX_CHARS]

tab1, tab2, tab3 = st.tabs(["📝 Summary", "🃏 Flashcards", "❓ Quiz"])

# ---------- Summary ----------
with tab1:
    if st.button("Generate summary"):
        with st.spinner("Reading your notes..."):
            result = ask_llm(
                f"Summarize these study notes in clear bullet points, then list 5 key terms.\n\n{text}"
            )
            if result:
                st.session_state["summary"] = result

    summary = st.session_state.get("summary", "")
    st.markdown(summary)
    if summary:
        st.download_button("⬇️ Download summary", summary, file_name="summary.txt")

# ---------- Flashcards ----------
with tab2:
    if st.button("Generate flashcards"):
        with st.spinner("Making flashcards..."):
            raw = ask_llm(
                f"Create {n_cards} flashcards from these notes. Return ONLY a JSON list of "
                f'objects like {{"q": "...", "a": "..."}} with no other text.\n\n{text}'
            )
            if raw:
                try:
                    st.session_state["cards"] = parse_json(raw)
                except (ValueError, json.JSONDecodeError):
                    st.error("Couldn't read the flashcards from the AI reply. Please try again.")

    cards = st.session_state.get("cards", [])
    try:
        for i, c in enumerate(cards, 1):
            with st.expander(f"Card {i}: {c['q']}"):
                st.write(c["a"])
        if cards:
            st.download_button(
                "⬇️ Download flashcards (CSV)", cards_to_csv(cards), file_name="flashcards.csv"
            )
    except (KeyError, TypeError):
        st.error("The flashcards came back in an unexpected format. Please generate again.")
        st.session_state["cards"] = []

# ---------- Quiz ----------
with tab3:
    if st.button("Generate quiz"):
        with st.spinner("Writing quiz..."):
            raw = ask_llm(
                f"Create {n_quiz} multiple-choice questions from these notes. Return ONLY a JSON list "
                f'of objects: {{"q": "...", "options": ["A","B","C","D"], "answer": "exact text of correct option", '
                f'"why": "short explanation"}}\n\n{text}'
            )
            if raw:
                try:
                    st.session_state["quiz"] = parse_json(raw)
                except (ValueError, json.JSONDecodeError):
                    st.error("Couldn't read the quiz from the AI reply. Please try again.")

    quiz = st.session_state.get("quiz", [])
    try:
        answers = {}
        for i, item in enumerate(quiz):
            answers[i] = st.radio(f"{i+1}. {item['q']}", item["options"], index=None, key=f"q{i}")

        if quiz and st.button("Check answers"):
            score = 0
            for i, item in enumerate(quiz):
                if answers[i] == item["answer"]:
                    score += 1
                    st.success(f"Q{i+1}: Correct")
                else:
                    st.error(f"Q{i+1}: Answer is **{item['answer']}**. {item['why']}")
            st.metric("Score", f"{score}/{len(quiz)}")
    except (KeyError, TypeError):
        st.error("The quiz came back in an unexpected format. Please generate again.")
        st.session_state["quiz"] = []
