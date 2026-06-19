import os
import json
import re
from groq import Groq
from dotenv import load_dotenv

load_dotenv()


def get_client():
    """
    Creates Groq client using API key from .env
    Get your FREE key at: https://console.groq.com
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY not found. "
            "Please add GROQ_API_KEY=your-key-here in your .env file."
        )
    return Groq(api_key=api_key)


def extract_json(text: str) -> dict:
    """
    Safely extracts JSON from LLM response.
    Handles markdown code fences that models sometimes add.
    """
    text = text.strip()
    text = re.sub(r'^```json\s*', '', text)
    text = re.sub(r'^```\s*', '', text)
    text = re.sub(r'\s*```$', '', text)
    text = text.strip()

    json_match = re.search(r'\{.*\}', text, re.DOTALL)
    if json_match:
        text = json_match.group()

    return json.loads(text)


def analyze_match(resume_text: str, jd_text: str) -> dict:
    """
    Sends resume + job description to Groq API (free).
    Returns a structured dict with score, keywords, and suggestions.
    """
    client = get_client()

    prompt = f"""You are an expert ATS (Applicant Tracking System) analyzer and career coach.

I will give you a resume and a job description. Your job is to:
1. Calculate an ATS match score (0-100) based on keyword overlap, skills match, and relevance
2. List keywords/skills that ARE present in both the resume and JD
3. List important keywords/skills from the JD that are MISSING from the resume
4. Give specific rewrite suggestions for resume bullets that could be improved
5. Write a short overall assessment

RESUME:
{resume_text}

JOB DESCRIPTION:
{jd_text}

Respond with ONLY a valid JSON object in exactly this format, no other text:
{{
  "score": <integer between 0 and 100>,
  "score_reason": "<one sentence explaining the score>",
  "matched_keywords": ["keyword1", "keyword2", "keyword3"],
  "missing_keywords": ["keyword1", "keyword2", "keyword3"],
  "rewrite_suggestions": [
    {{
      "section": "<e.g. Work Experience, Skills, Projects>",
      "original": "<the existing resume text or bullet>",
      "improved": "<the improved version with better keywords>",
      "reason": "<why this change helps ATS score>"
    }}
  ],
  "summary": "<2-3 sentence overall assessment of the resume-JD fit>",
  "top_tip": "<single most important action the candidate should take>"
}}

Important rules:
- matched_keywords: list 5-10 specific skills/tools/keywords found in BOTH
- missing_keywords: list 5-10 important keywords from JD that are absent from resume
- rewrite_suggestions: give 2-4 concrete, specific suggestions with real text
- Keep all text concise and actionable
"""

    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.3,
        max_tokens=2000,
    )

    raw_text = response.choices[0].message.content
    result = extract_json(raw_text)

    # Validate required fields, set defaults if missing
    result.setdefault("score", 0)
    result.setdefault("score_reason", "")
    result.setdefault("matched_keywords", [])
    result.setdefault("missing_keywords", [])
    result.setdefault("rewrite_suggestions", [])
    result.setdefault("summary", "")
    result.setdefault("top_tip", "")

    # Ensure score is a valid integer
    result["score"] = max(0, min(100, int(result["score"])))

    return result
