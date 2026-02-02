import requests
from bs4 import BeautifulSoup


def scrape_url(url: str) -> dict:
    """Fetch a URL and extract its main text content.

    Returns dict with keys: title, text, url.
    Raises ValueError if the page has no meaningful text content.
    Raises requests.HTTPError on non-2xx responses.
    """
    response = requests.get(url, timeout=15, headers={
        "User-Agent": "Mozilla/5.0 (compatible; RAGScraper/1.0)"
    })
    response.raise_for_status()

    soup = BeautifulSoup(response.text, "html.parser")

    # Remove non-content elements
    for tag in soup(["script", "style", "nav", "footer", "header", "aside", "noscript"]):
        tag.decompose()

    title = soup.title.string.strip() if soup.title and soup.title.string else ""
    text = soup.get_text(separator="\n", strip=True)

    if not text.strip():
        raise ValueError("Page contains no text content")

    return {"title": title, "text": text, "url": url}
