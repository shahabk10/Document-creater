# QuickAssign Ultimate — AI Document Creator for Students

AI SaaS-style Streamlit platform for students: structured assignment generation (export .docx/.pdf), AI-text humanising, and MCQ quiz generation with answer keys — with Supabase authentication and a credit system, powered by Google Gemini.

**▶ Try it:** https://nexoraailabs.netlify.app/demos/document-creator/

Built by [Shahab Ullah Khattak](https://github.com/shahabk10) · [Nexora AI](https://nexoraailabs.netlify.app/)

## Features

- Assignment writer with headings + references, .docx/.pdf export
- AI humanizer for natural-sounding text
- Quiz generator with answer keys
- Supabase email auth + credit-based usage
- Dark glassmorphism UI with Lottie animations

## Tech stack

- Python 3.10+
- Streamlit (web UI)
- See `requirements.txt` for the full dependency list

## Run locally

```bash
git clone https://github.com/shahabk10/Document-creater.git
cd Document-creater
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Project structure

```
Document-creater/
├── app.py
├── requirements.txt
├── src/
│   └── __init__.py
├── tests/
│   └── test_smoke.py
├── .gitignore
└── README.md
```

## Tests

```bash
pip install pytest
pytest -q
```

> **Configuration:** Requires your own Google Gemini API key and Supabase project credentials, supplied via Streamlit secrets / environment variables — never commit real keys.

## Author

Shahab Ullah Khattak — AI Engineer, Islamabad, Pakistan · [GitHub](https://github.com/shahabk10) · [Nexora AI](https://nexoraailabs.netlify.app/)
