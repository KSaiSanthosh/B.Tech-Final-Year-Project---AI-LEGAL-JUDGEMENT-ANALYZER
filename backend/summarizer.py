import os
from dotenv import load_dotenv
import google.generativeai as genai

# Load env
load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

# -------- AUTO-DETECT A WORKING MODEL --------
def get_working_model():
    for m in genai.list_models():
        if "generateContent" in m.supported_generation_methods:
            return genai.GenerativeModel(m.name)
    raise RuntimeError("No Gemini model with generateContent support found.")

model = get_working_model()

def summarize_judgement(text, language="English"):
    prompt = f"""
You are a legal expert.

Generate a FINAL JUDGEMENT SUMMARY in exactly 4 to 5 sentences.

Rules:
- Clearly state what judgement the court delivered (allowed / dismissed / quashed / referred etc.)
- Explain the REAL reasons based on the judgement text (not generic)
- Do NOT repeat background facts unnecessarily
- Output language must be strictly: {language}

Judgement Text:
{text}
"""

    response = model.generate_content(prompt)
    return response.text.strip()
