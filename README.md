# 📄 ATS Resume Matcher

An AI-powered web app that scores how well your resume matches a job description — and tells you exactly how to improve it.

Built with Python, Streamlit, and Claude AI API.

---

## What it does

- Upload your resume as a PDF
- Paste any job description
- Get an ATS match score (0–100)
- See matched and missing keywords highlighted
- Get specific rewrite suggestions for your resume bullets

---

## Tech Stack

- **Python 3.9+**
- **Streamlit** — web UI
- **Anthropic Claude API** — AI analysis
- **PyMuPDF** — PDF text extraction
- **python-dotenv** — environment variable management

---

## Setup & Run

### 1. Clone the repo
```bash
git clone https://github.com/yourusername/ats-matcher.git
cd ats-matcher
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 3. Add your API key
Create a `.env` file in the project root:
```
ANTHROPIC_API_KEY=your-api-key-here
```
Get your key at: https://console.anthropic.com

### 4. Run
```bash
streamlit run app.py
```
Opens at http://localhost:8501

---

## Project Structure

```
ats-matcher/
├── app.py            # Streamlit UI and main application logic
├── parser.py         # PDF text extraction
├── analyzer.py       # Claude API integration and response parsing
├── requirements.txt  # Python dependencies
├── .env              # API key (not committed to git)
└── README.md
```

---

## How it works

1. Resume PDF is parsed using PyMuPDF to extract clean text
2. Resume text + job description are sent to Claude API with a structured prompt
3. Claude returns a JSON response with score, keywords, and suggestions
4. Streamlit displays results with color-coded UI

---

## Note
Never commit your `.env` file. Add it to `.gitignore` before pushing to GitHub.
