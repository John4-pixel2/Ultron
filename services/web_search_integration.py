"""
🌐 Web Search Integration for Research Loop

Echte Web-Suche mit DuckDuckGo + Playwright Content Extraction
"""

import asyncio
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from urllib.parse import quote_plus
import json

# Make dependencies optional
try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False


@dataclass
class WebSearchResult:
    """Ergebnis einer Web-Suche"""
    title: str
    url: str
    snippet: str
    source: str  # 'duckduckgo', 'bing', etc.
    relevance_score: float = 0.0


@dataclass
class ExtractedContent:
    """Extrahierter Content von einer Webseite"""
    url: str
    title: str
    text: str
    metadata: Dict[str, Any]
    extraction_method: str  # 'playwright', 'readability', 'basic'


class WebSearcher:
    """
    Web-Suche mit DuckDuckGo (kein API-Key nötig)
    """
    
    DUCKDUCKGO_URL = "https://html.duckduckgo.com/html/"
    
    def __init__(self):
        self.session = None
        if REQUESTS_AVAILABLE:
            self.session = requests.Session()
            self.session.headers.update({
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            })
    
    async def search(
        self, 
        query: str, 
        num_results: int = 5,
        source_preference: List[str] = None
    ) -> List[WebSearchResult]:
        """
        Suche mit DuckDuckGo
        
        Args:
            query: Suchbegriff
            num_results: Anzahl Ergebnisse (max 10)
            source_preference: Bevorzugte Quellen (z.B. ['github.com', 'docs.python.org'])
        """
        if not REQUESTS_AVAILABLE:
            return self._mock_search(query, num_results)
        
        try:
            # DuckDuckGo HTML-Version (kein JS nötig)
            params = {'q': query}
            response = self.session.post(self.DUCKDUCKGO_URL, data=params, timeout=10)
            
            if response.status_code != 200:
                return self._mock_search(query, num_results)
            
            # Parse HTML-Ergebnisse
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')
            
            results = []
            for result in soup.select('.result')[:num_results]:
                title_elem = result.select_one('.result__a')
                snippet_elem = result.select_one('.result__snippet')
                
                if title_elem and snippet_elem:
                    url = title_elem.get('href', '')
                    # Skip Werbung
                    if 'duckduckgo.com' in url or 'javascript:' in url:
                        continue
                    
                    web_result = WebSearchResult(
                        title=title_elem.get_text(strip=True),
                        url=url,
                        snippet=snippet_elem.get_text(strip=True),
                        source='duckduckgo',
                        relevance_score=self._score_result(url, title_elem.get_text(strip=True), source_preference)
                    )
                    results.append(web_result)
            
            # Sortiere nach Relevanz
            results.sort(key=lambda r: r.relevance_score, reverse=True)
            return results
            
        except Exception as e:
            print(f"⚠️ Web search error: {e}")
            return self._mock_search(query, num_results)
    
    def _score_result(self, url: str, title: str, preferences: List[str]) -> float:
        """Bewerte Ergebnis-Relevanz"""
        score = 0.5  # Basis
        
        if preferences:
            for pref in preferences:
                if pref in url:
                    score += 0.3
        
        # Boost für vertrauenswürdige Domains
        trusted = ['github.com', 'docs.python.org', 'docs.python-requests.org', 
                   'realpython.com', 'stackoverflow.com', 'w3schools.com']
        for domain in trusted:
            if domain in url:
                score += 0.2
                break
        
        return min(score, 1.0)
    
    def _mock_search(self, query: str, num_results: int) -> List[WebSearchResult]:
        """Mock-Ergebnisse falls kein Internet/Requests verfügbar"""
        return [
            WebSearchResult(
                title=f"Mock result for: {query}",
                url=f"https://example.com/search?q={quote_plus(query)}",
                snippet="Mock search result - install requests+beautifulsoup4 for real search",
                source='mock',
                relevance_score=0.5
            )
        ]


class ContentExtractor:
    """
    Extrahiert lesbaren Content von Webseiten mit Playwright
    """
    
    def __init__(self):
        self.playwright = None
        self.browser = None
    
    async def extract(self, url: str) -> Optional[ExtractedContent]:
        """
        Extrahiert Content von URL
        
        Returns:
            ExtractedContent oder None bei Fehler
        """
        if not PLAYWRIGHT_AVAILABLE:
            return self._mock_extract(url)
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                # Timeout nach 10s
                await page.goto(url, wait_until='networkidle', timeout=10000)
                
                # Extrahiere lesbaren Text
                title = await page.title()
                
                # Versuche Artikel-Content zu finden
                article_selectors = [
                    'article',
                    '[role="main"]',
                    '.content',
                    '.documentation',
                    '.markdown-body',
                    'main',
                    '#content'
                ]
                
                text = ""
                for selector in article_selectors:
                    element = await page.query_selector(selector)
                    if element:
                        text = await element.inner_text()
                        if len(text) > 200:
                            break
                
                # Fallback: body text
                if not text:
                    body = await page.query_selector('body')
                    if body:
                        text = await body.inner_text()
                
                # Bereinige Text
                text = self._clean_text(text)
                
                await browser.close()
                
                return ExtractedContent(
                    url=url,
                    title=title,
                    text=text[:5000],  # Limit auf 5000 chars
                    metadata={
                        'char_count': len(text),
                        'extracted_selectors': article_selectors[:3]
                    },
                    extraction_method='playwright'
                )
                
        except Exception as e:
            print(f"⚠️ Extraction error for {url}: {e}")
            return self._mock_extract(url)
    
    def _clean_text(self, text: str) -> str:
        """Bereinige extrahierten Text"""
        # Entferne überflüssige Whitespace
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return '\n'.join(lines)
    
    def _mock_extract(self, url: str) -> ExtractedContent:
        """Mock-Extraktion"""
        return ExtractedContent(
            url=url,
            title=f"Mock: {url.split('/')[-1]}",
            text=f"Mock content from {url}. Install playwright for real extraction.",
            metadata={'mock': True},
            extraction_method='mock'
        )


class ResearchWebIntegration:
    """
    Kombiniert Web-Suche + Content-Extraktion für Research Loop
    """
    
    def __init__(self):
        self.searcher = WebSearcher()
        self.extractor = ContentExtractor()
    
    async def research_query(
        self, 
        query: str, 
        num_results: int = 3,
        extract_content: bool = True
    ) -> Dict[str, Any]:
        """
        Komplette Research-Pipeline: Suche → Extraktion → Synthese
        
        Args:
            query: Research-Frage
            num_results: Anzahl zu durchsuchender Ergebnisse
            extract_content: Ob Content extrahiert werden soll
        
        Returns:
            Dict mit search_results, extracted_contents, synthesized_info
        """
        # 1. Suche
        search_results = await self.searcher.search(query, num_results)
        
        # 2. Extrahiere Content (parallel)
        extracted = []
        if extract_content and PLAYWRIGHT_AVAILABLE:
            tasks = [
                self.extractor.extract(r.url) 
                for r in search_results[:num_results]
            ]
            extracted = await asyncio.gather(*tasks, return_exceptions=True)
            extracted = [e for e in extracted if isinstance(e, ExtractedContent)]
        
        # 3. Synthetisiere
        synthesis = self._synthesize(search_results, extracted, query)
        
        return {
            'query': query,
            'search_results': [
                {'title': r.title, 'url': r.url, 'snippet': r.snippet}
                for r in search_results
            ],
            'extracted_contents': [
                {'url': e.url, 'title': e.title, 'text_preview': e.text[:500]}
                for e in extracted
            ],
            'synthesis': synthesis,
            'sources_found': len(search_results),
            'sources_extracted': len(extracted)
        }
    
    def _synthesize(
        self, 
        search_results: List[WebSearchResult], 
        extracted: List[ExtractedContent],
        query: str
    ) -> Dict[str, Any]:
        """Einfache Synthese der Ergebnisse"""
        all_text = " ".join([e.text for e in extracted])
        
        # Extrahiere Schlüsselwörter (einfache Heuristik)
        words = query.lower().split()
        key_terms = [w for w in words if len(w) > 4]
        
        # Finde relevante Passagen
        relevant_snippets = []
        for e in extracted:
            paragraphs = e.text.split('\n\n')
            for para in paragraphs[:5]:  # Nur erste 5 Absätze
                if any(term in para.lower() for term in key_terms[:3]):
                    relevant_snippets.append(para[:300])
        
        return {
            'key_terms': key_terms[:5],
            'relevant_snippets': relevant_snippets[:5],
            'total_content_chars': len(all_text),
            'confidence_estimate': min(0.5 + (len(extracted) * 0.15), 0.9)
        }


# Quick test
if __name__ == "__main__":
    async def test():
        integration = ResearchWebIntegration()
        result = await integration.research_query(
            "Python async await tutorial",
            num_results=2
        )
        print(f"🔍 Query: {result['query']}")
        print(f"📊 Sources: {result['sources_found']}")
        print(f"📄 Extracted: {result['sources_extracted']}")
        print(f"\n📝 Synthesis:")
        print(json.dumps(result['synthesis'], indent=2))
    
    asyncio.run(test())
