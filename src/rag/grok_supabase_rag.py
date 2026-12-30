#!/usr/bin/env python3
"""
Grok + Supabase RAG Integration
Uses your existing Grok API and Supabase for intelligent code search
"""

import asyncio
import hashlib
import json
import os
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

try:
    import aiohttp
    from supabase import Client, create_client

    GROK_SUPABASE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Missing dependencies: {e}")
    print("Install with: pip install supabase aiohttp")
    GROK_SUPABASE_AVAILABLE = False


@dataclass
class CodeChunk:
    """Represents a chunk of code with metadata"""

    file_path: str
    content: str
    start_line: int
    end_line: int
    chunk_type: str
    metadata: Dict[str, Any]


class GrokSupabaseRAG:
    """RAG system using Grok embeddings and Supabase storage"""

    def __init__(
        self,
        supabase_url: str = None,
        supabase_key: str = None,
        grok_api_key: str = None,
    ):
        if not GROK_SUPABASE_AVAILABLE:
            raise ImportError("Required packages not installed")

        # Configuration
        self.supabase_url = supabase_url or os.getenv("SUPABASE_URL")
        self.supabase_key = supabase_key or os.getenv("SUPABASE_KEY")
        self.grok_api_key = grok_api_key or os.getenv("GROK_API_KEY")

        if not all([self.supabase_url, self.supabase_key, self.grok_api_key]):
            raise ValueError(
                "Missing credentials. Set SUPABASE_URL, SUPABASE_KEY, and GROK_API_KEY"
            )

        # Initialize clients
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        self.grok_api_key = self.grok_api_key

        print(f"🤖 Grok + Supabase RAG initialized")
        print(f"📊 Vector store: {self.supabase_url[:30]}...")
        print(f"🧠 AI: Grok API")

    async def get_grok_embedding(self, text: str) -> List[float]:
        """Get embedding using Grok API"""
        try:
            url = "https://api.x.ai/v1/embeddings"
            headers = {
                "Authorization": f"Bearer {self.grok_api_key}",
                "Content-Type": "application/json",
            }
            data = {
                "model": "grok-embed-v1",  # Adjust based on actual Grok model name
                "input": text[:8000],  # Limit text length
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result["data"][0]["embedding"]
                    else:
                        error_text = await response.text()
                        print(f"❌ Grok API error: {response.status} - {error_text}")
                        return []

        except Exception as e:
            print(f"❌ Embedding failed: {e}")
            return []

    async def setup_grok_database(self) -> bool:
        """Setup Supabase database for Grok RAG"""
        print("🔧 Setting up Grok + Supabase schema...")

        schema_sql = """
        -- Enable pgvector extension
        CREATE EXTENSION IF NOT EXISTS vector;

        -- Code embeddings table for Grok
        CREATE TABLE IF NOT EXISTS grok_code_embeddings (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            file_path TEXT NOT NULL,
            content TEXT NOT NULL,
            start_line INTEGER,
            end_line INTEGER,
            chunk_type TEXT,
            embedding vector(1536),  -- Assuming 1536 dimensions like OpenAI
            metadata JSONB,
            created_at TIMESTAMP DEFAULT NOW(),
            updated_at TIMESTAMP DEFAULT NOW(),
            file_hash TEXT,
            INDEX idx_file_path (file_path),
            INDEX idx_chunk_type (chunk_type),
            INDEX idx_created_at (created_at)
        );

        -- Grok search history
        CREATE TABLE IF NOT EXISTS grok_search_history (
            id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
            query TEXT NOT NULL,
            results JSONB,
            created_at TIMESTAMP DEFAULT NOW()
        );

        -- Grok similarity search function
        CREATE OR REPLACE FUNCTION grok_similarity_search(
            query_embedding vector(1536),
            match_threshold FLOAT DEFAULT 0.7,
            match_count INT DEFAULT 10
        )
        RETURNS TABLE(
            id UUID,
            file_path TEXT,
            content TEXT,
            start_line INTEGER,
            end_line INTEGER,
            chunk_type TEXT,
            metadata JSONB,
            similarity FLOAT
        )
        LANGUAGE sql
        AS $$
            SELECT
                gce.id,
                gce.file_path,
                gce.content,
                gce.start_line,
                gce.end_line,
                gce.chunk_type,
                gce.metadata,
                1 - (gce.embedding <=> query_embedding) as similarity
            FROM grok_code_embeddings gce
            WHERE 1 - (gce.embedding <=> query_embedding) > match_threshold
            ORDER BY similarity DESC
            LIMIT match_count;
        $$;
        """

        print("📝 Grok SQL schema ready. Run this in Supabase SQL Editor:")
        print("=" * 50)
        print(schema_sql)
        print("=" * 50)

        return True

    def chunk_code(self, file_path: str, content: str) -> List[CodeChunk]:
        """Split code into meaningful chunks (same as OpenAI version)"""
        chunks = []
        lines = content.split("\n")

        # Import statements
        imports = []
        for i, line in enumerate(lines):
            if line.strip().startswith(("import ", "from ")):
                imports.append(line)
            elif imports and not line.strip().startswith(
                ("import ", "from ", "#", " ")
            ):
                if imports:
                    chunks.append(
                        CodeChunk(
                            file_path=file_path,
                            content="\n".join(imports),
                            start_line=1,
                            end_line=i,
                            chunk_type="imports",
                            metadata={"file": file_path},
                        )
                    )
                imports = []

        # Functions and classes
        current_function = []
        function_start = 0
        current_class = []
        class_start = 0

        for i, line in enumerate(lines):
            stripped = line.strip()

            if stripped.startswith("class "):
                if current_class:
                    chunks.append(
                        CodeChunk(
                            file_path=file_path,
                            content="\n".join(current_class),
                            start_line=class_start,
                            end_line=i,
                            chunk_type="class",
                            metadata={"file": file_path},
                        )
                    )
                current_class = [line]
                class_start = i + 1

            elif stripped.startswith(("def ", "async def ")):
                if current_function:
                    chunks.append(
                        CodeChunk(
                            file_path=file_path,
                            content="\n".join(current_function),
                            start_line=function_start,
                            end_line=i,
                            chunk_type="function",
                            metadata={"file": file_path},
                        )
                    )
                current_function = [line]
                function_start = i + 1

            else:
                if current_function:
                    current_function.append(line)
                if current_class:
                    current_class.append(line)

        # Add remaining chunks
        if current_function:
            chunks.append(
                CodeChunk(
                    file_path=file_path,
                    content="\n".join(current_function),
                    start_line=function_start,
                    end_line=len(lines),
                    chunk_type="function",
                    metadata={"file": file_path},
                )
            )

        if current_class:
            chunks.append(
                CodeChunk(
                    file_path=file_path,
                    content="\n".join(current_class),
                    start_line=class_start,
                    end_line=len(lines),
                    chunk_type="class",
                    metadata={"file": file_path},
                )
            )

        return chunks

    def get_file_hash(self, file_path: str, content: str) -> str:
        """Generate hash for file content"""
        return hashlib.md5(content.encode()).hexdigest()

    async def index_code_with_grok(
        self, sitemap_path: str = "memory/code_sitemap.json"
    ) -> int:
        """Index code using Grok embeddings"""
        print(f"📚 Loading sitemap from {sitemap_path}")

        try:
            with open(sitemap_path, "r") as f:
                sitemap = json.load(f)

            total_chunks = 0
            indexed_files = 0

            for file_path, file_data in sitemap["files"].items():
                try:
                    # Read actual file content
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()

                    # Check if already indexed
                    file_hash = self.get_file_hash(file_path, content)
                    existing = (
                        self.supabase.table("grok_code_embeddings")
                        .select("id, file_hash")
                        .eq("file_path", file_path)
                        .execute()
                    )

                    if existing.data and existing.data[0].get("file_hash") == file_hash:
                        print(f"   ⏭️  Skipping unchanged: {Path(file_path).name}")
                        continue

                    # Delete existing embeddings
                    if existing.data:
                        self.supabase.table("grok_code_embeddings").delete().eq(
                            "file_path", file_path
                        ).execute()

                    # Chunk the code
                    chunks = self.chunk_code(file_path, content)
                    print(f"   📝 {Path(file_path).name}: {len(chunks)} chunks (Grok)")

                    # Index each chunk with Grok embeddings
                    for chunk in chunks:
                        embedding = await self.get_grok_embedding(chunk.content)
                        if embedding:
                            self.supabase.table("grok_code_embeddings").insert(
                                {
                                    "file_path": chunk.file_path,
                                    "content": chunk.content,
                                    "start_line": chunk.start_line,
                                    "end_line": chunk.end_line,
                                    "chunk_type": chunk.chunk_type,
                                    "embedding": embedding,
                                    "metadata": chunk.metadata,
                                    "file_hash": file_hash,
                                }
                            ).execute()
                            total_chunks += 1

                    indexed_files += 1

                except Exception as e:
                    print(f"   ❌ Failed to index {file_path}: {e}")

            print(f"✅ Indexed {indexed_files} files with Grok, {total_chunks} chunks")
            return total_chunks

        except Exception as e:
            print(f"❌ Failed to index with Grok: {e}")
            return 0

    async def search_code_with_grok(
        self, query: str, top_k: int = 5, threshold: float = 0.7
    ) -> List[Dict]:
        """Search code using Grok embeddings"""
        print(f"🔍 Grok searching: '{query}'")

        try:
            # Get query embedding from Grok
            query_embedding = await self.get_grok_embedding(query)
            if not query_embedding:
                return []

            # Search using Grok similarity function
            result = self.supabase.rpc(
                "grok_similarity_search",
                {
                    "query_embedding": query_embedding,
                    "match_threshold": threshold,
                    "match_count": top_k,
                },
            ).execute()

            # Log search
            self.supabase.table("grok_search_history").insert(
                {
                    "query": query,
                    "results": {"count": len(result.data), "threshold": threshold},
                }
            ).execute()

            print(f"   📊 Grok found {len(result.data)} results")
            return result.data

        except Exception as e:
            print(f"❌ Grok search failed: {e}")
            return []

    async def get_grok_code_context(
        self, query: str, max_context_length: int = 4000
    ) -> str:
        """Get relevant code context using Grok"""
        results = await self.search_code_with_grok(query, top_k=10, threshold=0.6)

        if not results:
            return "No relevant code found with Grok."

        context_parts = []
        current_length = 0

        for result in results:
            file_name = Path(result["file_path"]).name
            context_part = f"""
File: {file_name} (lines {result['start_line']}-{result['end_line']})
Type: {result['chunk_type']}
```python
{result['content']}
```
"""

            if current_length + len(context_part) > max_context_length:
                break

            context_parts.append(context_part)
            current_length += len(context_part)

        return "\n".join(context_parts)

    async def ask_grok_about_code(self, query: str, context: str = None) -> str:
        """Ask Grok questions about your code"""
        try:
            # Get context if not provided
            if not context:
                context = await self.get_grok_code_context(query)

            # Call Grok chat API
            url = "https://api.x.ai/v1/chat/completions"
            headers = {
                "Authorization": f"Bearer {self.grok_api_key}",
                "Content-Type": "application/json",
            }
            data = {
                "model": "grok-beta",  # Use appropriate Grok model
                "messages": [
                    {
                        "role": "system",
                        "content": "You are an expert code analyst. Analyze the provided code context and answer questions accurately.",
                    },
                    {
                        "role": "user",
                        "content": f"Question: {query}\n\nCode Context:\n{context}",
                    },
                ],
                "max_tokens": 1000,
                "temperature": 0.3,
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(url, headers=headers, json=data) as response:
                    if response.status == 200:
                        result = await response.json()
                        return result["choices"][0]["message"]["content"]
                    else:
                        error_text = await response.text()
                        return f"Grok API error: {response.status} - {error_text}"

        except Exception as e:
            return f"Failed to ask Grok: {e}"


# CLI interface
async def main():
    """CLI for Grok + Supabase RAG"""
    import argparse

    parser = argparse.ArgumentParser(description="Grok + Supabase Code RAG")
    parser.add_argument("action", choices=["setup", "index", "search", "ask"])
    parser.add_argument("--query", help="Search query or question")
    parser.add_argument(
        "--sitemap", default="memory/code_sitemap.json", help="Sitemap path"
    )

    args = parser.parse_args()

    try:
        rag = GrokSupabaseRAG()

        if args.action == "setup":
            await rag.setup_grok_database()

        elif args.action == "index":
            await rag.index_code_with_grok(args.sitemap)

        elif args.action == "search":
            if not args.query:
                print("❌ --query required for search")
                return

            results = await rag.search_code_with_grok(args.query)
            for result in results:
                print(f"\n📄 {Path(result['file_path']).name} ({result['chunk_type']})")
                print(f"📍 Lines {result['start_line']}-{result['end_line']}")
                print(f"🎯 Similarity: {result['similarity']:.3f}")
                print(f"```python")
                print(
                    result["content"][:200] + "..."
                    if len(result["content"]) > 200
                    else result["content"]
                )
                print(f"```")

        elif args.action == "ask":
            if not args.query:
                print("❌ --query required for ask")
                return

            answer = await rag.ask_grok_about_code(args.query)
            print(f"\n🤖 Grok's Answer:")
            print("=" * 50)
            print(answer)

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
