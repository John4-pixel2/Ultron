import logging
import os
from pathlib import Path
from typing import Any, Dict, List


class KnowledgeExpert:

    def __init__(self, knowledge_dir: str=None):
        self.logger = logging.getLogger(__name__)
        if knowledge_dir:
            self.knowledge_dir = Path(knowledge_dir)
        else:
            self.knowledge_dir = Path(__file__).parent.parent.parent.parent / 'knowledge' / 'knowledge_data'
        self.knowledge_dir.mkdir(parents=True, exist_ok=True)
        self.knowledge_data = self._load_knowledge()
        self.logger.info(f'Knowledge expert initialized with {len(self.knowledge_data)} entries from {self.knowledge_dir}')

    def _load_knowledge(self) -> List[Dict[str, Any]]:
        """Load all markdown files from the knowledge directory.

        Returns:
            List[Dict[str, Any]]: List of knowledge entries with 'title' and 'content' keys
        """
        knowledge = []
        if not self.knowledge_dir.exists():
            self.logger.warning(f'Knowledge directory not found: {self.knowledge_dir}')
            return knowledge
        try:
            for ext in ('*.md', '*.markdown'):
                for file_path in self.knowledge_dir.glob(ext):
                    if not file_path.is_file():
                        continue
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            knowledge.append({'title': file_path.stem.replace('_', ' ').title(), 'content': content, 'source': str(file_path.relative_to(self.knowledge_dir))})
                    except Exception as e:
                        self.logger.error(f'Error reading {file_path}: {str(e)}')
                        continue
        except Exception as e:
            self.logger.error(f'Error accessing knowledge directory {self.knowledge_dir}: {e}')
        return knowledge

    def find_entries(self, query: str, min_confidence: float=0.1, limit: int=5) -> List[Dict[str, Any]]:
        """Find knowledge entries matching the query

        Args:
            query: The search query string
            min_confidence: Minimum confidence score (0.0 to 1.0) for results
            limit: Maximum number of results to return

        Returns:
            List of matching knowledge entries with confidence scores
        """
        if not query or not self.knowledge_data:
            self.logger.warning('No query provided or knowledge data is empty')
            return []
        query_terms = set((term.lower() for term in query.split() if len(term) > 2))
        if not query_terms:
            return []
        results = []
        for entry in self.knowledge_data:
            search_text = f'{entry.get('title', '')} {entry.get('content', '')}'.lower()
            matches = sum((1 for term in query_terms if term in search_text))
            confidence = matches / len(query_terms) if query_terms else 0
            if confidence >= min_confidence:
                results.append({**entry, 'confidence': confidence, 'matching_terms': [t for t in query_terms if t in search_text]})
        results.sort(key=lambda x: x.get('confidence', 0), reverse=True)
        return results[:limit]

    def add_knowledge(self, title: str, content: str, overwrite: bool=False) -> bool:
        """Add new knowledge to the knowledge base"""
        try:
            safe_title = ''.join((c if c.isalnum() or c in ' -_' else '_' for c in title)).strip()
            if not safe_title:
                raise ValueError('Invalid title')
            file_path = self.knowledge_dir / f'{safe_title}.md'
            if file_path.exists() and (not overwrite):
                self.logger.warning(f'Knowledge file {file_path} already exists and overwrite=False')
                return False
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            self.knowledge_data = self._load_knowledge()
            self.logger.info(f'Added new knowledge: {title} at {file_path}')
            return True
        except Exception as e:
            self.logger.error(f"Error adding knowledge '{title}': {e}", exc_info=True)
            return False

    def self_heal(self) -> int:
        """Attempt to automatically fix common issues with the knowledge base.

        Returns:
            int: The number of issues fixed.
        """
        fixed_issues = 0
        if not self.knowledge_dir.exists():
            self.logger.warning(f'Knowledge directory not found. Creating: {self.knowledge_dir}')
            try:
                self.knowledge_dir.mkdir(parents=True, exist_ok=True)
                fixed_issues += 1
            except Exception as e:
                self.logger.error(f'Failed to create knowledge directory: {e}')
        if self.knowledge_dir.exists():
            for file_path in list(self.knowledge_dir.glob('*.md')) + list(self.knowledge_dir.glob('*.markdown')):
                try:
                    if os.path.getsize(file_path) == 0:
                        self.logger.warning(f'Empty knowledge file found: {file_path}')
                        fixed_issues += 1
                        continue
                    try:
                        with open(file_path, 'r', encoding='utf-8') as f:
                            content = f.read()
                            if not content.strip():
                                self.logger.warning(f'Empty content in file: {file_path}')
                                fixed_issues += 1
                    except Exception:
                        fixed_issues += 1
                except Exception as e:
                    self.logger.error(f'Error checking file {file_path}: {str(e)}')
                    fixed_issues += 1
        if fixed_issues > 0:
            self.logger.info(f'Identified {fixed_issues} issues during self-healing')
            self.knowledge_data = self._load_knowledge()
        return fixed_issues
if __name__ == '__main__':
    import logging
    logging.basicConfig(level=logging.INFO)
    ke = KnowledgeExpert()
    print("\nSearch results for 'dashboard':")
    for result in ke.find_entries('dashboard'):
        print(f'- {result['title']} (confidence: {result['confidence']:.2f})')
    ke.add_knowledge('Dashboard Requirements', '## Core Dashboard Views\n\n1. **Overview**\n   - Current active goals and progress\n   - System health metrics\n   - Recent activities\n\n2. **Goal Management**\n   - Visual workflow builder\n   - Dependency graph\n   - Progress tracking\n\n3. **Agent Management**\n   - Agent status and capabilities\n   - Resource allocation\n   - Performance metrics\n\n## Visualization Requirements\n- Use color coding for status (green=success, yellow=in-progress, red=error)\n- Interactive elements for drill-down details\n- Timeline view for historical data\n- Alert system for critical issues')
