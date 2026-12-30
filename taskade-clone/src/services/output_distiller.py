"""
Output Distillation - fastsh-inspired optimization
Reduce context from 150 KB to < 8.8 KB (94% reduction)
"""

import re
from typing import Dict, List, Tuple
from datetime import datetime, timedelta
import hashlib


class OutputDistiller:
    """Distill large outputs into compact structural maps"""
    
    def __init__(self):
        self.cache = {}  # Local cache with 1 hour TTL
        self.cache_ttl = timedelta(hours=1)
    
    def distill_html(self, html: str, max_size: int = 8800) -> str:
        """
        Convert HTML to structural map
        
        Args:
            html: HTML content
            max_size: Maximum size in bytes
        
        Returns:
            Compact structural map (< 8.8 KB)
        """
        if len(html) <= max_size:
            return html
        
        # Extract structure
        structure = self._extract_html_structure(html)
        
        # Format as line-numbered map
        distilled = self._format_structural_map(structure)
        
        # Ensure size limit
        if len(distilled) > max_size:
            distilled = distilled[:max_size]
        
        return distilled
    
    def distill_logs(self, logs: str, max_size: int = 8800) -> str:
        """
        Convert logs to structural map
        
        Args:
            logs: Log content
            max_size: Maximum size in bytes
        
        Returns:
            Compact structural map
        """
        if len(logs) <= max_size:
            return logs
        
        # Extract key events
        structure = self._extract_log_structure(logs)
        
        # Format as line-numbered map
        distilled = self._format_structural_map(structure)
        
        # Ensure size limit
        if len(distilled) > max_size:
            distilled = distilled[:max_size]
        
        return distilled
    
    def cache_content(self, url: str, content: str):
        """Cache content locally for 1 hour"""
        cache_key = self._generate_cache_key(url)
        self.cache[cache_key] = {
            "content": content,
            "cached_at": datetime.now()
        }
    
    def query_cached(self, url: str, query_type: str, **kwargs) -> Optional[str]:
        """
        Query cached content
        
        Args:
            url: Original URL
            query_type: Type of query (section, find, lines)
            **kwargs: Query parameters
        
        Returns:
            Queried content or None
        """
        cache_key = self._generate_cache_key(url)
        
        if cache_key not in self.cache:
            return None
        
        cached = self.cache[cache_key]
        
        # Check TTL
        if datetime.now() - cached["cached_at"] > self.cache_ttl:
            del self.cache[cache_key]
            return None
        
        content = cached["content"]
        
        # Apply query
        if query_type == "section":
            return self._query_section(content, kwargs.get("section"))
        elif query_type == "find":
            return self._query_find(content, kwargs.get("pattern"))
        elif query_type == "lines":
            return self._query_lines(content, kwargs.get("start"), kwargs.get("end"))
        
        return content
    
    def _extract_html_structure(self, html: str) -> List[Dict]:
        """Extract HTML structure (headings, sections, lists)"""
        structure = []
        
        # Extract headings
        for match in re.finditer(r'<h([1-6])>(.*?)</h\1>', html, re.IGNORECASE):
            structure.append({
                "type": "heading",
                "level": match.group(1),
                "content": match.group(2).strip(),
                "line": html[:match.start()].count('\n')
            })
        
        # Extract paragraphs
        for match in re.finditer(r'<p>(.*?)</p>', html, re.IGNORECASE):
            content = match.group(1).strip()
            if len(content) < 200:  # Only short paragraphs
                structure.append({
                    "type": "paragraph",
                    "content": content,
                    "line": html[:match.start()].count('\n')
                })
        
        # Extract lists
        for match in re.finditer(r'<li>(.*?)</li>', html, re.IGNORECASE):
            structure.append({
                "type": "list_item",
                "content": match.group(1).strip(),
                "line": html[:match.start()].count('\n')
            })
        
        return structure
    
    def _extract_log_structure(self, logs: str) -> List[Dict]:
        """Extract log structure (errors, warnings, key events)"""
        structure = []
        lines = logs.split('\n')
        
        for i, line in enumerate(lines):
            # Extract errors
            if 'ERROR' in line or 'error' in line:
                structure.append({
                    "type": "error",
                    "content": line.strip(),
                    "line": i
                })
            # Extract warnings
            elif 'WARNING' in line or 'warning' in line:
                structure.append({
                    "type": "warning",
                    "content": line.strip(),
                    "line": i
                })
            # Extract key events (INFO with timestamps)
            elif 'INFO' in line and re.match(r'\d{4}-\d{2}-\d{2}', line):
                structure.append({
                    "type": "info",
                    "content": line.strip(),
                    "line": i
                })
        
        return structure
    
    def _format_structural_map(self, structure: List[Dict]) -> str:
        """Format structure as line-numbered map"""
        lines = []
        
        for item in structure:
            prefix = f"L{item['line']}"
            if item['type'] == 'heading':
                lines.append(f"{prefix} [H{item.get('level', '?')}] {item['content']}")
            elif item['type'] == 'error':
                lines.append(f"{prefix} [ERROR] {item['content']}")
            elif item['type'] == 'warning':
                lines.append(f"{prefix} [WARN] {item['content']}")
            elif item['type'] == 'info':
                lines.append(f"{prefix} [INFO] {item['content']}")
            else:
                lines.append(f"{prefix} {item['content']}")
        
        return '\n'.join(lines)
    
    def _query_section(self, content: str, section: str) -> Optional[str]:
        """Query specific section from content"""
        # Simple implementation - can be enhanced
        if section in content:
            start = content.find(section)
            end = content.find('\n\n', start)
            return content[start:end] if end != -1 else content[start:]
        return None
    
    def _query_find(self, content: str, pattern: str) -> Optional[str]:
        """Find pattern in content"""
        match = re.search(pattern, content, re.IGNORECASE)
        if match:
            start = max(0, match.start() - 100)
            end = min(len(content), match.end() + 100)
            return content[start:end]
        return None
    
    def _query_lines(self, content: str, start: int, end: int) -> Optional[str]:
        """Query specific lines from content"""
        lines = content.split('\n')
        if start < 0 or end >= len(lines):
            return None
        return '\n'.join(lines[start:end])
    
    def _generate_cache_key(self, url: str) -> str:
        """Generate cache key from URL"""
        return hashlib.md5(url.encode()).hexdigest()
    
    def get_cache_stats(self) -> Dict:
        """Get cache statistics"""
        return {
            "cached_items": len(self.cache),
            "cache_ttl_hours": self.cache_ttl.total_seconds() / 3600
        }
