import os
import json
import re
from dotenv import load_dotenv
from google import genai

# ----------------------------
# Load API Key
# ----------------------------
load_dotenv()
API_KEY = os.getenv("GENAI_API_KEY")

if not API_KEY:
    raise ValueError("GENAI_API_KEY missing in .env")

client = genai.Client(api_key=API_KEY)

# ----------------------------
# Prompt Template
# ----------------------------
KEYWORD_PROMPT = """
You are a clinical pharmacist expert in evidence-based medicine.

Given the following research question, generate a concise list of 5 keywords or key phrases
that would be useful to search for scientific literature.  

Requirements:
- Each keyword or phrase should be 1–3 words if possible.
- Focus on the drug/intervention, outcome, patient population, and study design.
- Output strictly in JSON format as a single array of strings:

{
  "keywords": ["keyword1", "keyword2", "..."]
}

Research Question:
"{PROMPT}"
"""


# ----------------------------
# Utility: remove ```json ... ```
# ----------------------------
def clean_code_fences(text: str) -> str:
    """
    Extract JSON from inside ```json ... ``` or ``` ... ``` fences.
    """
    fenced = re.findall(r"```(?:json)?\s*(.*?)```", text, re.DOTALL)
    if fenced:
        return fenced[0].strip()
    return text.strip()


# ----------------------------
# Main function
# ----------------------------
def generate_keywords(prompt: str):
    """
    Calls Gemini-2.0-flash to generate 5–10 keywords for a split research prompt.
    Returns a list of strings.
    """
    full_prompt = KEYWORD_PROMPT.replace("{PROMPT}", prompt)

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=full_prompt
    )

    raw_text = response.text
    cleaned = clean_code_fences(raw_text)

    try:
        data = json.loads(cleaned)
        return data["keywords"]  # ✅ list of strings
    except Exception as e:
        raise ValueError(f"Could not parse JSON from Gemini.\nReturned text:\n{raw_text}") from e


# ----------------------------
# Quick test
# ----------------------------
if __name__ == "__main__":
    test_prompt = "As a clinical pharmacist, what randomized trials evaluate gabapentin for postoperative pain after trauma surgery?"
    keywords = generate_keywords(test_prompt)
    
    import json
    print(json.dumps(keywords, indent=2))
