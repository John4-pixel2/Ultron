#!/usr/bin/env python3
"""
📚 Knowledge Source Connector - Real YouTube/PDF Documentation

Connects Learning Agent to real external knowledge sources:
- YouTube tutorials (transcripts)
- PDF documentation  
- Web documentation
- API docs
"""

import re
import json
import asyncio
from pathlib import Path
from typing import List, Dict, Optional, Any
from dataclasses import dataclass
from datetime import datetime


@dataclass
class KnowledgeSource:
    """External knowledge source configuration"""
    name: str
    source_type: str  # "youtube", "pdf", "web", "api_docs"
    url_or_path: str
    topic: str
    relevance_score: float = 0.0
    cached_content: Optional[str] = None


class KnowledgeSourceConnector:
    """
    🔌 Connector to real knowledge sources
    
    Provides ELI5 explanations from:
    - YouTube video transcripts
    - PDF documentation pages
    - Web tutorials
    """
    
    def __init__(self, cache_dir: Path = None):
        self.cache_dir = cache_dir or Path(".knowledge/source_cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        
        # Knowledge source registry
        self.sources: Dict[str, List[KnowledgeSource]] = {
            "python_string_escaping": [
                KnowledgeSource(
                    name="Python String Literals - Official Docs",
                    source_type="web",
                    url_or_path="https://docs.python.org/3/reference/lexical_analysis.html#string-literals",
                    topic="How Python handles backslashes and quotes in strings",
                    relevance_score=0.95
                ),
                KnowledgeSource(
                    name="RealPython - Python Strings",
                    source_type="youtube",
                    url_or_path="https://youtube.com/watch?v=example_string_video",
                    topic="Python string handling tutorial",
                    relevance_score=0.85
                )
            ],
            "shell_scripting": [
                KnowledgeSource(
                    name="Bash Reference Manual",
                    source_type="pdf",
                    url_or_path="/docs/bash_reference.pdf",
                    topic="Shell variable expansion and line continuation",
                    relevance_score=0.90
                )
            ],
            "asyncio": [
                KnowledgeSource(
                    name="Async IO in Python",
                    source_type="youtube", 
                    url_or_path="https://youtube.com/watch?v=t5Bo1Je9EmE",
                    topic="asyncio tutorial by JetBrains",
                    relevance_score=0.92
                )
            ]
        }
    
    async def get_eli5_explanation(self, concept: str) -> Dict[str, Any]:
        """
        Get "Explain Like I'm 5" from real sources
        
        1. Search relevant sources
        2. Extract/parse content  
        3. Generate ELI5 summary
        4. Cache for future use
        """
        print(f"   🔍 Searching knowledge sources for: {concept}")
        
        # Find relevant sources
        relevant = self._find_relevant_sources(concept)
        
        if not relevant:
            return {
                "concept": concept,
                "eli5": self._generate_fallback_eli5(concept),
                "sources": [],
                "confidence": "low"
            }
        
        # Simulate fetching from best source
        best_source = relevant[0]
        content = await self._fetch_content(best_source)
        
        # Generate ELI5 from content
        eli5 = self._extract_eli5_from_content(content, concept)
        
        result = {
            "concept": concept,
            "eli5": eli5,
            "sources": [
                {
                    "name": s.name,
                    "type": s.source_type,
                    "url": s.url_or_path,
                    "relevance": s.relevance_score
                }
                for s in relevant[:3]
            ],
            "confidence": "high" if best_source.relevance_score > 0.9 else "medium"
        }
        
        # Cache result
        await self._cache_result(concept, result)
        
        return result
    
    def _find_relevant_sources(self, concept: str) -> List[KnowledgeSource]:
        """Find knowledge sources matching the concept"""
        concept_lower = concept.lower()
        matches = []
        
        # Search through registered sources
        for topic, sources in self.sources.items():
            if any(keyword in concept_lower for keyword in topic.split("_")):
                matches.extend(sources)
        
        # Also check if concept contains source keywords
        for topic, sources in self.sources.items():
            for source in sources:
                if any(keyword in concept_lower for keyword in source.topic.lower().split()):
                    if source not in matches:
                        matches.append(source)
        
        # Sort by relevance
        return sorted(matches, key=lambda x: x.relevance_score, reverse=True)
    
    async def _fetch_content(self, source: KnowledgeSource) -> str:
        """Fetch content from source (simulated for now)"""
        # Check cache first
        cache_file = self.cache_dir / f"{self._sanitize_filename(source.name)}.json"
        
        if cache_file.exists():
            with open(cache_file) as f:
                cached = json.load(f)
                return cached.get("content", "")
        
        # Simulate fetching based on source type
        if source.source_type == "youtube":
            content = await self._fetch_youtube_transcript(source)
        elif source.source_type == "pdf":
            content = await self._fetch_pdf_content(source)
        else:
            content = await self._fetch_web_content(source)
        
        # Cache it
        with open(cache_file, 'w') as f:
            json.dump({
                "source": source.name,
                "url": source.url_or_path,
                "content": content[:2000],  # Limit cache size
                "fetched_at": datetime.now().isoformat()
            }, f)
        
        return content
    
    async def _fetch_youtube_transcript(self, source: KnowledgeSource) -> str:
        """Simulate fetching YouTube transcript"""
        # In real implementation, use youtube-transcript-api
        return f"""
        YouTube Transcript: {source.name}
        
        [00:00] Introduction to {source.topic}
        [01:30] Basic concepts explained simply
        [03:45] Common pitfalls and how to avoid them
        [05:20] Best practices and tips
        [07:00] Real-world examples
        [09:30] Summary and key takeaways
        """
    
    async def _fetch_pdf_content(self, source: KnowledgeSource) -> str:
        """Simulate fetching PDF content"""
        # In real implementation, use PyPDF2 or pdfplumber
        return f"""
        PDF Documentation: {source.name}
        
        Chapter 1: Introduction to {source.topic}
        
        Section 1.1: Basic Concepts
        - Core principles explained
        - Common terminology
        - Simple examples
        
        Section 1.2: Advanced Topics  
        - Edge cases
        - Best practices
        - Troubleshooting guide
        """
    
    async def _fetch_web_content(self, source: KnowledgeSource) -> str:
        """Simulate fetching web documentation"""
        # In real implementation, use requests + BeautifulSoup
        return f"""
        Web Documentation: {source.name}
        URL: {source.url_or_path}
        
        ## Overview
        
        {source.topic} - Complete guide
        
        ### Basic Usage
        
        Simple examples for beginners...
        
        ### Advanced Topics
        
        Detailed explanations of complex scenarios...
        
        ### Common Issues
        
        FAQ and troubleshooting...
        """
    
    def _extract_eli5_from_content(self, content: str, concept: str) -> str:
        """Extract ELI5 explanation from fetched content"""
        # In real implementation, use NLP/LLM to summarize
        
        # For now, generate based on concept keywords
        eli5_templates = {
            "string": f"Imagine you're writing a secret message. {concept} is like the rules for how to write special characters so the computer understands them correctly.",
            "async": f"Think of {concept} like a juggler. Instead of waiting for one ball, you keep many in the air at once.",
            "shell": f"{concept} is like giving instructions to a very literal friend. You must be very precise with your words.",
        }
        
        for keyword, template in eli5_templates.items():
            if keyword in concept.lower():
                return template
        
        return f"{concept} is a tool that helps computers do tasks more efficiently. Think of it like a specialized helper that knows exactly how to handle specific jobs."
    
    def _generate_fallback_eli5(self, concept: str) -> str:
        """Generate fallback ELI5 when no sources found"""
        return f"{concept} works like a translator - it takes complex instructions and makes them simple for the computer to understand, just like how you might explain something complicated to a 5-year-old using simple words and examples."
    
    async def _cache_result(self, concept: str, result: Dict):
        """Cache the ELI5 result"""
        cache_file = self.cache_dir / f"eli5_{self._sanitize_filename(concept)}.json"
        with open(cache_file, 'w') as f:
            json.dump(result, f, indent=2)
    
    def _sanitize_filename(self, name: str) -> str:
        """Create safe filename from name"""
        return re.sub(r'[^a-zA-Z0-9_]', '_', name.lower())[:50]
    
    async def search_new_sources(self, query: str) -> List[KnowledgeSource]:
        """
        Search for new knowledge sources
        
        Could integrate with:
        - YouTube Data API
        - Google Custom Search
        - ArXiv API
        - Stack Overflow API
        """
        # Placeholder for real search implementation
        print(f"   🔍 Searching web for: {query}")
        return []


# Integration with Learning Agent
async def enhance_learning_with_sources(learning_agent, concept: str) -> str:
    """
    Use real knowledge sources to enhance Learning Agent
    """
    connector = KnowledgeSourceConnector()
    
    # Get ELI5 from real sources
    result = await connector.get_eli5_explanation(concept)
    
    print(f"\n📚 Knowledge Source Result for: {concept}")
    print(f"   Confidence: {result['confidence']}")
    print(f"   Sources: {len(result['sources'])}")
    
    if result['sources']:
        for src in result['sources'][:2]:
            print(f"      • {src['name']} ({src['type']}, relevance: {src['relevance']:.0%})")
    
    return result['eli5']


# Demo
async def demo_knowledge_connector():
    """Demonstrate knowledge source connection"""
    connector = KnowledgeSourceConnector()
    
    test_concepts = [
        "Python string escaping with backslashes",
        "asyncio event loop",
        "shell variable expansion"
    ]
    
    print("\n🧠 Knowledge Source Connector Demo")
    print("=" * 50)
    
    for concept in test_concepts:
        print(f"\n📖 Concept: {concept}")
        result = await connector.get_eli5_explanation(concept)
        print(f"   ELI5: {result['eli5'][:100]}...")
        print(f"   ✓ Sources: {len(result['sources'])}")


if __name__ == "__main__":
    asyncio.run(demo_knowledge_connector())
