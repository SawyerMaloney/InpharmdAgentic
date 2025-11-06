import os
import json
import re
from dotenv import load_dotenv
from google import genai

# ----------------------------
# Load API key
# ----------------------------
load_dotenv()
API_KEY = os.getenv("GENAI_API_KEY")

if not API_KEY:
    raise ValueError("GENAI_API_KEY missing in .env")

client = genai.Client(api_key=API_KEY)

# ----------------------------
# Prompt Template (NO rationale)
# ----------------------------
SPLIT_PROMPT = """
You are a clinical pharmacist trained in evidence assessment, drug therapy evaluation,
and postoperative pain management.

Split the following clinician inquiry into 4–6 distinct, researchable subquestions.

Each subquestion MUST:
- Begin with exactly: "As a clinical pharmacist..."
- Be a single concise question suitable for scientific literature search
- Output strictly in JSON format:

{
  "prompts": [
    "As a clinical pharmacist, ...?",
    "As a clinical pharmacist, ...?",
    ...
  ]
}

Inquiry: "{QUESTION}"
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
def split_question(question: str):
    """
    Calls Gemini-2.0-flash to split a clinician question into multiple
    pharmacist-style research queries. Returns a simple Python list of strings.
    """
    prompt = SPLIT_PROMPT.replace("{QUESTION}", question)

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )

    raw = response.text
    cleaned = clean_code_fences(raw)

    try:
        data = json.loads(cleaned)
        return data["prompts"]   # ✅ list of strings
    except Exception as e:
        raise ValueError(f"Could not parse JSON from Gemini.\nReturned text:\n{raw}") from e


# ----------------------------
# Quick manual test
# ----------------------------
if __name__ == "__main__":
    q = "What is the evidence to support the use of gabapentin for pain control after trauma surgery?"
    result = split_question(q)
    print(json.dumps(result, indent=2))
