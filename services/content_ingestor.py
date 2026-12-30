"""
🍷 Layer 1: Multi-Modal Content Ingestion

Liest und versteht Inhalte aus verschiedenen Quellen:
- Webpages (via Playwright)
- PDFs
- Images (via llava-phi3)
- Conversations
- Code repositories

Part of the Research Loop Architecture for Master Sommelier.
"""

import asyncio
import json
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from pathlib import Path
from datetime import datetime


@dataclass
class ProcessedContent:
    """Strukturierte Verarbeitung von Content"""
    source: str
    structured_data: Dict[str, Any]
    confidence: float
    gaps: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)
    ingested_at: datetime = field(default_factory=datetime.now)


@dataclass
class ResearchNeed:
    """Eine erkannte Wissenslücke"""
    type: str  # missing_concept, low_confidence, missing_practical_example, etc.
    concept: str
    priority: str  # high, medium, low
    suggested_sources: List[str] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)


class MultiModalIngestor:
    """
    Multi-Modal Content Ingestion Engine
    
    Liest und versteht Inhalte aus verschiedenen Quellen.
    Integriert mit Decision Framework für institutionelles Lernen.
    """
    
    def __init__(self, llm_client=None):
        self.llm_client = llm_client
        self.ingestion_history: List[ProcessedContent] = []
    
    async def ingest(self, source: Dict[str, Any]) -> ProcessedContent:
        """
        Ingest content from various sources.
        
        Args:
            source: {
                "type": "webpage|pdf|image|code|conversation",
                "url": "...",
                "selector": "main article",  # Optional
                "context": {"user_goal": "learn Python decorators"}
            }
        """
        source_type = source.get("type", "webpage")
        
        if source_type == "webpage":
            return await self._ingest_webpage(source)
        elif source_type == "pdf":
            return await self._ingest_pdf(source)
        elif source_type == "image":
            return await self._ingest_image(source)
        elif source_type == "conversation":
            return await self._ingest_conversation(source)
        elif source_type == "code":
            return await self._ingest_code(source)
        else:
            raise ValueError(f"Unknown source type: {source_type}")
    
    async def _ingest_webpage(self, source: Dict[str, Any]) -> ProcessedContent:
        """Extrahiere + strukturiere Web-Content mit Playwright"""
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            return ProcessedContent(
                source=source.get("url", "unknown"),
                structured_data={"error": "playwright not installed"},
                confidence=0.0,
                gaps=["playwright not available for web ingestion"]
            )
        
        url = source.get("url")
        selector = source.get("selector", "body")
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto(url, wait_until="networkidle")
                
                # Extrahiere relevanten Content (nicht nur innerText)
                content = await page.eval_on_selector(
                    selector,
                    """el => ({
                        text: el.innerText,
                        html: el.innerHTML,
                        title: document.title,
                        url: document.URL,
                        headings: Array.from(el.querySelectorAll('h1, h2, h3')).map(h => h.innerText),
                        links: Array.from(el.querySelectorAll('a[href]')).map(a => a.href).slice(0, 10)
                    })"""
                )
                
                await browser.close()
                
                # Strukturiere mit LLM
                structured = await self._structure_content_with_llm(
                    content['text'][:4000],
                    content['title'],
                    source.get("context", {})
                )
                
                return ProcessedContent(
                    source=url,
                    structured_data=structured,
                    confidence=structured.get("confidence", 0.7),
                    gaps=structured.get("gaps", []),
                    metadata={
                        "title": content['title'],
                        "headings": content.get('headings', []),
                        "links": content.get('links', [])
                    }
                )
                
        except Exception as e:
            return ProcessedContent(
                source=url,
                structured_data={"error": str(e)},
                confidence=0.0,
                gaps=[f"Failed to ingest webpage: {str(e)}"]
            )
    
    async def _ingest_pdf(self, source: Dict[str, Any]) -> ProcessedContent:
        """PDF Ingestion mit Text-Extraktion"""
        # TODO: Implement PDF parsing (PyPDF2, pdfplumber, etc.)
        return ProcessedContent(
            source=source.get("path", "unknown"),
            structured_data={"note": "PDF ingestion not yet implemented"},
            confidence=0.0,
            gaps=["PDF parser not implemented"]
        )
    
    async def _ingest_image(self, source: Dict[str, Any]) -> ProcessedContent:
        """Image Ingestion via llava-phi3 oder ähnliches Vision-Modell"""
        # TODO: Implement vision model integration
        return ProcessedContent(
            source=source.get("path", "unknown"),
            structured_data={"note": "Image ingestion not yet implemented"},
            confidence=0.0,
            gaps=["Vision model not implemented"]
        )
    
    async def _ingest_conversation(self, source: Dict[str, Any]) -> ProcessedContent:
        """Conversation Ingestion (z.B. Whisper Transkription)"""
        conversation = source.get("content", "")
        
        structured = await self._structure_content_with_llm(
            conversation,
            "Conversation Analysis",
            source.get("context", {})
        )
        
        return ProcessedContent(
            source=source.get("id", "conversation"),
            structured_data=structured,
            confidence=0.8,
            gaps=structured.get("gaps", [])
        )
    
    async def _ingest_code(self, source: Dict[str, Any]) -> ProcessedContent:
        """Code Repository Ingestion"""
        # TODO: Implement code analysis (AST parsing, etc.)
        return ProcessedContent(
            source=source.get("repo", "unknown"),
            structured_data={"note": "Code ingestion not yet implemented"},
            confidence=0.0,
            gaps=["Code parser not implemented"]
        )
    
    async def _structure_content_with_llm(
        self, 
        content: str, 
        title: str,
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Strukturiere Content mit LLM"""
        
        prompt = f"""
        Analysiere folgenden Content und extrahiere:
        1. Hauptthema (main_topic)
        2. Schlüsselkonzepte (key_concepts) - Liste
        3. Code-Beispiele (code_examples) - Liste falls vorhanden
        4. Offene Fragen / Unklarheiten (uncertainties) - Liste
        5. Vertrauen in die Analyse 0.0-1.0 (confidence)
        6. Wissenslücken die externe Recherche benötigen (gaps) - Liste
        
        Context: {context}
        Title: {title}
        
        Content:
        {content[:3000]}
        
        Return as JSON:
        {{
            "main_topic": "...",
            "key_concepts": ["..."],
            "code_examples": ["..."],
            "uncertainties": ["..."],
            "confidence": 0.8,
            "gaps": ["..."]
        }}
        """
        
        # Fallback wenn kein LLM Client verfügbar
        if self.llm_client is None:
            return {
                "main_topic": title,
                "key_concepts": self._extract_keywords(content),
                "code_examples": [],
                "uncertainties": ["No LLM available for deep analysis"],
                "confidence": 0.5,
                "gaps": ["LLM integration needed for full analysis"]
            }
        
        try:
            # Versuche LLM-Analyse
            response = await self.llm_client.get_json_response(
                system_prompt="You are a content analysis expert. Extract structured information.",
                user_prompt=prompt
            )
            
            if response.get("success"):
                return response.get("data", {})
            else:
                return {
                    "main_topic": title,
                    "key_concepts": self._extract_keywords(content),
                    "code_examples": [],
                    "uncertainties": [f"LLM error: {response.get('error', 'unknown')}"],
                    "confidence": 0.3,
                    "gaps": ["LLM analysis failed"]
                }
                
        except Exception as e:
            return {
                "main_topic": title,
                "key_concepts": self._extract_keywords(content),
                "code_examples": [],
                "uncertainties": [str(e)],
                "confidence": 0.2,
                "gaps": [f"Exception during LLM analysis: {str(e)}"]
            }
    
    def _extract_keywords(self, text: str) -> List[str]:
        """Simple keyword extraction ohne LLM"""
        # Simple frequency-based extraction
        words = text.lower().split()
        # Filter common words
        stopwords = {"the", "a", "an", "is", "are", "was", "were", "be", "been", "being",
                     "have", "has", "had", "do", "does", "did", "will", "would", "could",
                     "should", "may", "might", "must", "can", "this", "that", "these",
                     "those", "in", "on", "at", "to", "for", "of", "with", "and", "or"}
        
        word_freq = {}
        for word in words:
            word = word.strip(".,!?;:'\"()")
            if len(word) > 4 and word not in stopwords:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        # Top 10 keywords
        sorted_words = sorted(word_freq.items(), key=lambda x: x[1], reverse=True)
        return [word for word, _ in sorted_words[:10]]


# Convenience function
async def ingest_webpage(url: str, selector: str = "body", llm_client=None) -> ProcessedContent:
    """Quick ingest function for webpages"""
    ingestor = MultiModalIngestor(llm_client)
    return await ingestor.ingest({
        "type": "webpage",
        "url": url,
        "selector": selector
    })
