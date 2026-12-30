import asyncio
import json
import re
from pathlib import Path
from typing import Any, Coroutine, Dict, List

import aiofiles
import numpy as np

from ..base import BasePlugin, SearchResult


class EnhancedSearchPlugin(BasePlugin):
    """Enhanced code search with semantic understanding."""

    def __init__(self, config: Dict=None):
        super().__init__(config)
        self.model = None
        self.code_index = {}
        self.semantic_enabled = self.config.get('semantic_enabled', True)
        self.index_path = Path(self.config.get('index_path', 'data/search_index.json'))
        self.model_name = self.config.get('model_name', 'all-MiniLM-L6-v2')

    async def _setup(self) -> None:
        """Initialize the search plugin."""
        self.logger.info('Initializing EnhancedSearchPlugin...')
        await self._load_or_create_index()
        if self.semantic_enabled:
            await self._load_semantic_model()
        self.logger.info('EnhancedSearchPlugin initialized')

    async def _load_semantic_model(self) -> None:
        """Load the sentence transformer model."""
        try:
            from sentence_transformers import SentenceTransformer
            self.logger.info(f'Loading semantic model: {self.model_name}')
            self.model = await asyncio.get_event_loop().run_in_executor(None, SentenceTransformer, self.model_name)
        except ImportError:
            self.logger.warning('sentence-transformers not installed. Semantic search will be disabled. Install with: pip install sentence-transformers')
            self.semantic_enabled = False

    async def _load_or_create_index(self) -> None:
        """Load or create the search index."""
        if self.index_path.exists():
            await self._load_index()
        else:
            await self._create_initial_index()

    async def _load_index(self) -> None:
        """Load the search index from disk."""
        try:
            async with aiofiles.open(self.index_path, 'r') as f:
                data = json.loads(await f.read())
                self.code_index = {path: {**item, 'embedding': np.array(item['embedding']) if item.get('embedding') else None} for path, item in data.items()}
            self.logger.info(f'Loaded search index with {len(self.code_index)} items')
        except Exception as e:
            self.logger.error(f'Error loading search index: {e}')
            await self._create_initial_index()

    async def _create_initial_index(self) -> None:
        """Create an initial empty index."""
        self.code_index = {}
        await self._save_index()

    async def _save_index(self) -> None:
        """Save the search index to disk."""
        try:
            self.index_path.parent.mkdir(parents=True, exist_ok=True)
            serializable_index = {path: {k: v.tolist() if hasattr(v, 'tolist') else v for k, v in item.items()} for path, item in self.code_index.items()}
            async with aiofiles.open(self.index_path, 'w') as f:
                await f.write(json.dumps(serializable_index, indent=2))
        except Exception as e:
            self.logger.error(f'Error saving search index: {e}')

    async def process(self, query: str, context: Dict=None) -> List[SearchResult]:
        """Process search query with multiple strategies."""
        context = context or {}
        results = []
        search_coroutines = [self._text_search(query, context)]
        if self.semantic_enabled:
            search_coroutines.append(self._semantic_search(query, context))
        all_results = []
        if search_coroutines:
            all_results = await asyncio.gather(*search_coroutines)
        for strategy_results in all_results:
            results.extend(strategy_results)
        return self._rank_results(query, results)

    async def _text_search(self, query: str, context: Dict) -> List[SearchResult]:
        """Perform text-based search."""
        results = []
        query_terms = set(re.findall('\\w+', query.lower()))
        for path, item in self.code_index.items():
            content = f'{item.get('content', '')} {item.get('metadata', {}).get('comments', '')}'
            content_terms = set(re.findall('\\w+', content.lower()))
            common_terms = query_terms.intersection(content_terms)
            if common_terms:
                score = len(common_terms) / len(query_terms)
                results.append(SearchResult(file_path=path, score=score, metadata=item.get('metadata', {}), search_type='text'))
        return results

    async def _semantic_search(self, query: str, context: Dict) -> List[SearchResult]:
        """Perform semantic search using embeddings."""
        if not self.model:
            return []
        try:
            from sklearn.metrics.pairwise import cosine_similarity
            query_embedding = await asyncio.get_event_loop().run_in_executor(None, lambda: self.model.encode([query])[0])
            results = []
            for path, item in self.code_index.items():
                if 'embedding' not in item or item['embedding'] is None:
                    continue
                similarity = cosine_similarity([query_embedding], [item['embedding']])[0][0]
                if similarity > 0.5:
                    results.append(SearchResult(file_path=path, score=float(similarity), metadata=item.get('metadata', {}), search_type='semantic'))
            return results
        except Exception as e:
            self.logger.error(f'Error in semantic search: {e}')
            return []

    def _rank_results(self, query: str, results: List[SearchResult]) -> List[SearchResult]:
        """Rank and deduplicate search results."""
        results_by_path = {}
        for result in results:
            if result.file_path not in results_by_path or result.score > results_by_path[result.file_path].score:
                results_by_path[result.file_path] = result
        sorted_results = sorted(results_by_path.values(), key=lambda x: x.score, reverse=True)
        return sorted_results[:self.config.get('max_results', 10)]

    async def index_file(self, file_path: str, content: str, metadata: Dict=None) -> None:
        """Index a file for searching."""
        metadata = metadata or {}
        self.code_index[file_path] = {'content': content, 'metadata': metadata, 'embedding': None}
        if self.semantic_enabled and self.model:
            try:
                embedding = await asyncio.get_event_loop().run_in_executor(None, lambda: self.model.encode([content])[0])
                self.code_index[file_path]['embedding'] = embedding
            except Exception as e:
                self.logger.error(f'Error generating embedding for {file_path}: {e}')
        if len(self.code_index) % 10 == 0:
            await self._save_index()

    async def cleanup(self) -> None:
        """Clean up resources and save index."""
        await self._save_index()
        if hasattr(self.model, 'cpu'):
            self.model.cpu()
