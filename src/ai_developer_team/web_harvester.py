import asyncio
import json
import re
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Set, Union
from urllib.parse import urlparse

# Attempt to import required libraries, with graceful fallback
try:
    import aiohttp
    import trafilatura
    from bs4 import BeautifulSoup

    LIBS_AVAILABLE = True
except ImportError:
    LIBS_AVAILABLE = False


class WebHarvester:
    """
    A harvester for fetching, parsing, and extracting intelligence from web pages.
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.cache_dir = project_root / ".mission_data" / "web_cache"
        self.cache_dir.mkdir(exist_ok=True)

    async def harvest_url(self, url: str) -> Dict[str, Any]:
        """
        Fetches content from a URL, extracts key information, and provides an intelligence summary.

        Args:
            url: The URL to harvest.

        Returns:
            A dictionary containing the harvested intelligence.
        """
        if not LIBS_AVAILABLE:
            return self._fallback_response(
                url,
                "Required libraries (aiohttp, trafilatura, beautifulsoup4) are not installed.",
            )

        # Check cache first
        cached_data = self._get_from_cache(url)
        if cached_data:
            cached_data["status"] = "cached"
            return cached_data

        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=15) as response:
                    if response.status != 200:
                        return self._fallback_response(
                            url, f"HTTP Error: {response.status}"
                        )

                    html_content = await response.text()

                    # Extract main content using trafilatura
                    main_content_text = trafilatura.extract(
                        html_content, include_comments=False, include_tables=False
                    )

                    if not main_content_text:
                        # Fallback for single-page apps or JavaScript-heavy sites
                        main_content_text = self._beautifulsoup_fallback_extraction(
                            html_content
                        )

                    # Basic metadata extraction with BeautifulSoup
                    soup = BeautifulSoup(html_content, "html.parser")
                    title = soup.title.string if soup.title else "No Title Found"

                    # Intelligence Analysis
                    summary = self._generate_summary(main_content_text)
                    keywords = self._extract_keywords(main_content_text)
                    links = self._extract_links(html_content, url)

                    intelligence_score = self._calculate_intelligence_score(
                        main_content_text, title, links
                    )

                    result = {
                        "source": url,
                        "status": "harvested",
                        "title": title,
                        "summary": summary,
                        "keywords": list(keywords),
                        "links": list(links),
                        "intelligence_score": intelligence_score,
                        "harvest_time": datetime.now().isoformat(),
                    }

                    # Save to cache
                    self._save_to_cache(url, result)

                    return result

        except asyncio.TimeoutError:
            return self._fallback_response(url, "Request timed out.")
        except Exception as e:
            return self._fallback_response(url, f"An unexpected error occurred: {e}")

    def _beautifulsoup_fallback_extraction(self, html_content: str) -> str:
        """A simple text extraction fallback using BeautifulSoup."""
        soup = BeautifulSoup(html_content, "html.parser")
        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()
        text = soup.get_text(separator=" ", strip=True)
        return " ".join(text.split())  # Normalize whitespace

    def _generate_summary(self, text: str) -> str:
        """Generates a simple summary from the text."""
        if not text:
            return "Content could not be extracted."
        return text[:500].strip() + "..."

    def _extract_keywords(self, text: str) -> Set[str]:
        """Extracts simple keywords based on word frequency (and some heuristics)."""
        if not text:
            return set()

        words = re.findall(r"\b\w{4,15}\b", text.lower())
        # A simple stopword list
        stopwords = set(
            [
                "this",
                "that",
                "with",
                "from",
                "your",
                "they",
                "their",
                "what",
                "which",
                "who",
                "and",
                "the",
                "for",
                "are",
                "is",
            ]
        )

        # Count word frequency
        word_counts = {}
        for word in words:
            if word not in stopwords:
                word_counts[word] = word_counts.get(word, 0) + 1

        # Get top 10 keywords
        sorted_keywords = sorted(
            word_counts.items(), key=lambda item: item[1], reverse=True
        )
        return {word for word, count in sorted_keywords[:10]}

    def _extract_links(self, html_content: str, base_url: str) -> Set[str]:
        """Extracts all absolute links from the page."""
        soup = BeautifulSoup(html_content, "html.parser")
        links = set()
        parsed_base = urlparse(base_url)

        for a_tag in soup.find_all("a", href=True):
            href = a_tag["href"]
            if href.startswith("http"):
                links.add(href)
            elif href.startswith("/"):
                # Construct absolute URL
                absolute_link = f"{parsed_base.scheme}://{parsed_base.netloc}{href}"
                links.add(absolute_link)

        return links

    def _calculate_intelligence_score(
        self, text: str, title: str, links: Set[str]
    ) -> float:
        """Calculates a score based on content quality."""
        score = 0.0
        if text:
            score += 0.5 * min(
                len(text) / 5000, 1.0
            )  # Content length (up to 5000 chars)
        if title and "no title" not in title.lower():
            score += 0.2
        if links:
            score += 0.1 * min(len(links) / 50, 1.0)  # Number of links (up to 50)

        # Bonus for having keywords
        if self._extract_keywords(text):
            score += 0.2

        return min(score, 1.0)

    def _fallback_response(self, url: str, error_message: str) -> Dict[str, Any]:
        """Creates a standardized response for when harvesting fails."""
        return {
            "source": url,
            "status": "failed",
            "error": error_message,
            "title": "N/A",
            "summary": "Could not process the URL.",
            "keywords": [],
            "links": [],
            "intelligence_score": 0.0,
            "harvest_time": datetime.now().isoformat(),
        }

    def _get_cache_filename(self, url: str) -> Path:
        """Generates a cache filename from a URL."""
        url_hash = str(abs(hash(url)))
        return self.cache_dir / f"{url_hash}.json"

    def _get_from_cache(self, url: str) -> Union[Dict[str, Any], None]:
        """Retrieves a cached result for a URL if it exists and is not too old."""
        cache_file = self._get_cache_filename(url)
        if cache_file.exists():
            with open(cache_file, "r") as f:
                data = json.load(f)
            # Optional: Add cache expiry logic here if needed
            return data
        return None

    def _save_to_cache(self, url: str, data: Dict[str, Any]):
        """Saves a result to the cache."""
        cache_file = self._get_cache_filename(url)
        with open(cache_file, "w") as f:
            json.dump(data, f, indent=2)


async def main():
    """A simple test function for the WebHarvester."""
    if not LIBS_AVAILABLE:
        print("Cannot run test: Required libraries are missing.")
        return

    harvester = WebHarvester(Path(__file__).parent.parent.parent)
    test_url = "https://agents.sabrina.dev/"

    print(f"Harvesting: {test_url}")
    result = await harvester.harvest_url(test_url)

    print("\n--- HARVEST RESULTS ---")
    print(f"Status: {result['status']}")
    if result["status"] == "failed":
        print(f"Error: {result['error']}")
    else:
        print(f"Title: {result['title']}")
        print(f"Intelligence Score: {result['intelligence_score']:.1%}")
        print(f"Summary: {result['summary']}")
        print(f"Keywords: {result['keywords']}")
        print(f"Found {len(result['links'])} links.")
    print("-----------------------")


if __name__ == "__main__":
    asyncio.run(main())
