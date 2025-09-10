import os
import requests
from bs4 import BeautifulSoup
import cohere

SERPAPI_API_KEY = os.getenv("SERPAPI_API_KEY")
COHERE_API_KEY = os.getenv("COHERE_API_KEY")

if not SERPAPI_API_KEY or not COHERE_API_KEY:
    print("Missing API key(s). Please set SERPAPI_API_KEY and COHERE_API_KEY.")
    exit(1)

co = cohere.Client(COHERE_API_KEY)
print("API Keys successfully loaded.")

def serpapi_search(company, role):
    print("[INFO] Searching the web...")
    url = "https://serpapi.com/search"
    params = {
        "engine": "google",
        "q": f"{company} {role}",
        "api_key": SERPAPI_API_KEY
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        return [res["link"] for res in data.get("organic_results", [])[:5]]
    except Exception as e:
        print(f"[ERROR] SerpAPI failed: {e}")
        return []

def fetch_page_text(url):
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "html.parser")
        return " ".join([p.get_text() for p in soup.find_all("p")])
    except Exception as e:
        print(f"[WARN] Could not fetch {url}: {e}")
        return ""

def summarise_with_chat(text, company, role):
    try:
        response = co.chat(
            model="command-a-03-2025",
            message=f"Summarize this into a research report about the company '{company}' and the job role '{role}':\n\n{text}",
        )
        return response.text.strip()
    except Exception as e:
        print(f"[ERROR] Cohere chat failed: {e}")
        return ""
def main():
    company = input("Enter Company Name: ").strip()
    role = input("Enter Job Role: ").strip()

    links = serpapi_search(company, role)
    if not links:
        print("[ERROR] No links found.")
        return

    print(f"[INFO] Found {len(links)} links.")
    all_text = ""
    for link in links:
        print(f"[INFO] Fetching text from: {link}")
        all_text += fetch_page_text(link) + "\n"

    if not all_text.strip():
        print("[ERROR] No text found to summarize.")
        return

    print("[INFO] Summarising with Cohere Chat...")
    report = summarise_with_chat(all_text, company, role)

    print("\n======= RESEARCH REPORT =======")
    print(report)
    print("===============================")

if __name__ == "__main__":
    main()
