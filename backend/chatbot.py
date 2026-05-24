import os
from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

model = None

def get_model():
    global model
    if model is None:
        for m in genai.list_models():
            if "generateContent" in m.supported_generation_methods:
                model = genai.GenerativeModel(m.name)
                break
    return model


def answer_question(judgement_text, question, language="English"):
    model = get_model()

    prompt = f"""
You are a legal AI assistant.

Answer the user's question strictly based on the given judgement text.

Rules:
- Do NOT give general knowledge
- Answer only from the document
- If answer not found, say: "Answer not found in the document"
- Keep answer clear and simple
- Language: {language}

Judgement Text:
{judgement_text}

Question:
{question}
"""

    response = model.generate_content(prompt)
    return response.text.strip()