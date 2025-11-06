from Bio import Entrez
import time

# ----------------------------
# Configure your email here
# ----------------------------
Entrez.email = "sawyerdmaloney@gmail.com"  # Replace with your email

# Rate limiting: NCBI recommends no more than 3 requests per second
MIN_DELAY = 0.34  # ~3 requests per second
_last_request_time = 0


def _rate_limit():
    """Ensure we respect NCBI rate limit."""
    global _last_request_time
    elapsed = time.time() - _last_request_time
    if elapsed < MIN_DELAY:
        time.sleep(MIN_DELAY - elapsed)
    _last_request_time = time.time()


# ----------------------------
# Main search function
# ----------------------------
def search_pubmed(keywords, max_results=3):
    """
    Search PubMed using a list of keywords.
    
    Parameters:
        keywords (list of str): keywords to search for
        max_results (int): number of top papers to return

    Returns:
        List of dictionaries:
        [
            {
                "title": str,
                "authors": [str],
                "year": str,
                "url": str
            },
            ...
        ]
    """
    if not keywords:
        return []

    # Build the query string
    query = " AND ".join(keywords)

    # ----------------------------
    # Step 1: Search for article IDs
    # ----------------------------
    _rate_limit()
    try:
        handle = Entrez.esearch(db="pubmed", term=query, retmax=max_results)
        record = Entrez.read(handle)
        handle.close()
        id_list = record.get("IdList", [])
        if not id_list:
            return []
    except Exception as e:
        print(f"ERROR: Failed to search PubMed: {e}")
        return []

    # ----------------------------
    # Step 2: Fetch metadata for each article
    # ----------------------------
    _rate_limit()
    try:
        handle = Entrez.efetch(db="pubmed", id=id_list, retmode="xml")
        records = Entrez.read(handle)
        handle.close()
    except Exception as e:
        print(f"ERROR: Failed to fetch PubMed metadata: {e}")
        return []

    # ----------------------------
    # Step 3: Parse metadata
    # ----------------------------
    papers = []
    for article in records.get("PubmedArticle", []):
        try:
            art = article["MedlineCitation"]["Article"]
            title = art.get("ArticleTitle")
            authors = [
                f"{a.get('ForeName', '')} {a.get('LastName', '')}".strip()
                for a in art.get("AuthorList", [])
                if "ForeName" in a and "LastName" in a
            ]
            year = art.get("Journal", {}).get("JournalIssue", {}).get("PubDate", {}).get("Year")
            pmid = article["MedlineCitation"]["PMID"]
            url = f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
            papers.append({
                "title": title,
                "authors": authors,
                "year": year,
                "url": url
            })
        except Exception:
            continue

    return papers


# ----------------------------
# Quick test
# ----------------------------
if __name__ == "__main__":
    keywords_list = ["gabapentin", "postoperative pain", "trauma surgery"]
    papers = search_pubmed(keywords_list, max_results=3)

    import json
    print(json.dumps(papers, indent=2))
