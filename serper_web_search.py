import os
import requests
from dotenv import load_dotenv

# ----------------------------
# Load API Key
# ----------------------------
load_dotenv()
SERPER_API_KEY = os.getenv("SERPER_API_KEY")

if not SERPER_API_KEY:
    raise ValueError("SERPER_API_KEY missing in .env")

SERPER_ENDPOINT = "https://google.serper.dev/search"

# ----------------------------
# Search Function
# ----------------------------
def web_search_serper(keywords: list, limit: int = 5):
    """
    Search the web using Serper.dev API with a list of keywords.
    
    Parameters:
        keywords (list): list of strings to include in the search
        limit (int): number of results to return (default 5)
    
    Returns a list of dictionaries:
    [
        {
            "title": str,
            "snippet": str,
            "url": str,
            "source": str
        },
        ...
    ]
    """
    if not keywords:
        return []

    # Combine keywords into a single query string
    query = " ".join(keywords)

    headers = {"X-API-KEY": SERPER_API_KEY}
    payload = {"q": query, "num": limit}

    try:
        response = requests.post(SERPER_ENDPOINT, json=payload, headers=headers)
        response.raise_for_status()
        data = response.json()
    except Exception as e:
        print(f"Error calling Serper API: {e}")
        return []

    results = []
    for item in data.get("organic", []):
        results.append({
            "title": item.get("title"),
            "snippet": item.get("snippet"),
            "url": item.get("link"),
            "source": item.get("source")
        })
    return results

# ----------------------------
# Quick test
# ----------------------------
if __name__ == "__main__":
    test_keywords = ["gabapentin", "postoperative pain", "trauma surgery", "randomized trial"]
    web_results = web_search_serper(test_keywords, limit=5)
    
    import json
    print(json.dumps(web_results, indent=2))
