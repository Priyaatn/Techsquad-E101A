

import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import re

class WebNavAssistant:
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept-Language": "en-US,en;q=0.9",
            "Accept": "text/html,application/xhtml+xml"
        })
        self.soup = None
        self.base_url = ""

    def load_site(self, url):
        url = url.strip(' "\'')
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        print(f"Connecting to {url}...")

        try:
            response = self.session.get(url, timeout=15, allow_redirects=True)

            if response.status_code != 200:
                print(f"Website returned status code: {response.status_code}")
                return False

            if not response.text or len(response.text) < 500:
                print("Website blocked the request or returned empty content.")
                return False

            self.soup = BeautifulSoup(response.text, 'html.parser')
            self.base_url = response.url

            print("Site loaded successfully. Navigation and content analyzed.")
            return True

        except requests.exceptions.RequestException as e:
            print(f"Network error: {e}")
            return False

        except Exception as e:
            print(f"Unexpected error: {e}")
            return False

    def get_response(self, user_query):
        if not self.soup:
            return "No website loaded. Please load a site first."

        query_lower = user_query.lower().strip()

        stopwords = {
            'the', 'is', 'at', 'which', 'on', 'a', 'an', 'and',
            'or', 'for', 'to', 'of', 'in', 'with', 'i', 'me', 'my'
        }

        query_tokens = set(re.findall(r'\w+', query_lower)) - stopwords

        if not query_tokens:
            return "Please ask a clearer question."

        candidates = []

        # Search links
        for a in self.soup.find_all('a', href=True):
            text = a.get_text(" ", strip=True)
            href = a['href'].strip()

            if not text or href.startswith(('javascript:', '#', 'mailto:', 'tel:')):
                continue

            full_text = (text + " " + a.get('title', '')).lower()
            score = sum(10 for token in query_tokens if token in full_text)

            if query_lower in full_text:
                score += 30

            if score > 0:
                candidates.append({
                    "type": "link",
                    "text": text,
                    "url": urljoin(self.base_url, href),
                    "score": score
                })

        # Search content
        for tag in self.soup.find_all(['h1', 'h2', 'h3', 'p', 'li']):
            text = tag.get_text(" ", strip=True)
            if len(text) < 30:
                continue

            text_lower = text.lower()
            score = sum(10 for token in query_tokens if token in text_lower)

            if query_lower in text_lower:
                score += 20

            if score > 0:
                candidates.append({
                    "type": "text",
                    "content": text,
                    "score": score
                })

        if not candidates:
            return "I couldn't find matching information on this page."

        candidates.sort(key=lambda x: x['score'], reverse=True)

        response = []

        links = [c for c in candidates if c['type'] == 'link'][:3]
        text = [c for c in candidates if c['type'] == 'text'][:1]

        if links:
            response.append("🔗 Relevant pages:")
            for l in links:
                response.append(f"- {l['text']} → {l['url']}")

        if text:
            snippet = text[0]['content'][:300]
            response.append("\n📄 Related information:")
            response.append(f"\"{snippet}...\"")

        return "\n".join(response)


if __name__ == "__main__":
    assistant = WebNavAssistant()

    print("=== AI Website Navigation Assistant ===")

    url = input("\nEnter website URL: ").strip()
    if not url:
        print("No URL provided. Exiting.")
        exit()

    if assistant.load_site(url):
        print("\nAsk questions about the website (type 'exit' to quit)")
        while True:
            try:
                q = input("\nUser: ")
                if q.lower() in ("exit", "quit"):
                    break
                print("\nAssistant:", assistant.get_response(q))
            except KeyboardInterrupt:
                print("\nExiting...")
                break
