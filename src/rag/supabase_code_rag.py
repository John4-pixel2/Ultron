#!/usr/bin/env python3
"""
Supabase RAG Integration for Code Mapper
Enables semantic search and context-aware AI responses for project code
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
    import tiktoken
    from openai import OpenAI
    from supabase import Client, create_client

    SUPABASE_AVAILABLE = True
except ImportError as e:
    print(f"⚠️  Optional dependencies missing: {e}")
    SUPABASE_AVAILABLE = False


@dataclass
class CodeChunk:
    """Represents a chunk of code with metadata"""

    file_path: str
    content: str
    start_line: int
    end_line: int
    chunk_type: str  # function, class, import, docstring
    metadata: Dict[str, Any]


class SupabaseCodeRAG:
    """RAG system for code using Supabase as vector store"""

    def __init__(
        self, supabase_url: str = None, supabase_key: str = None, openai_key: str = None
    ):
        if not SUPABASE_AVAILABLE:
            raise ImportError(
                "Required packages not installed. Install with: pip install supabase openai tiktoken"
            )

        # Configuration
        self.supabase_url = supabase_url or os.getenv("SUPABASE_URL")
        self.supabase_key = supabase_key or os.getenv("SUPABASE_KEY")
        self.openai_key = openai_key or os.getenv("OPENAI_API_KEY")

        if not all([self.supabase_url, self.supabase_key, self.openai_key]):
            raise ValueError(
                "Missing required credentials. Set SUPABASE_URL, SUPABASE_KEY, and OPENAI_API_KEY"
            )

        # Initialize clients
        self.supabase: Client = create_client(self.supabase_url, self.supabase_key)
        self.openai = OpenAI(api_key=self.openai_key)
        self.tokenizer = tiktoken.encoding_for_model("text-embedding-3-small")

        print(f"🔗 Supabase RAG initialized")
        print(f"📊 Vector store: {self.supabase_url[:30]}...")

    async def setup_database(self) -> bool:
        """Setup Supabase database schema for code RAG"""
        print("🔧 Setting up Supabase schema...")

        try:
            # Create tables schema
            schema_sql = """
            -- Enable pgvector extension
            CREATE EXTENSION IF NOT EXISTS vector;

            -- Code embeddings table
            CREATE TABLE IF NOT EXISTS code_embeddings (
                id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
                file_path TEXT NOT NULL,
                content TEXT NOT NULL,
                start_line INTEGER,
                end_line INTEGER,
                chunk_type TEXT,
                embedding vector(1536),
                metadata JSONB,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW(),
                file_hash TEXT,
                INDEX idx_file_path (file_path),
                INDEX idx_chunk_type (chunk_type),
                INDEX idx_created_at (created_at)
            );

            -- Code search history
            CREATE TABLE IF NOT EXISTS search_history (
                id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
                query TEXT NOT NULL,
                results JSONB,
                created_at TIMESTAMP DEFAULT NOW()
            );

            -- Similarity search function
            CREATE OR REPLACE FUNCTION similarity_search(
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
                    ce.id,
                    ce.file_path,
                    ce.content,
                    ce.start_line,
                    ce.end_line,
                    ce.chunk_type,
                    ce.metadata,
                    1 - (ce.embedding <=> query_embedding) as similarity
                FROM code_embeddings ce
                WHERE 1 - (ce.embedding <=> query_embedding) > match_threshold
                ORDER BY similarity DESC
                LIMIT match_count;
            $$;
            """

            # Execute schema setup (you'll need to run this manually in Supabase SQL editor)
            print("📝 Schema SQL generated. Run this in Supabase SQL Editor:")
            print("=" * 50)
            print(schema_sql)
            print("=" * 50)

            return True

        except Exception as e:
            print(f"❌ Schema setup failed: {e}")
            return False

    def get_embedding(self, text: str) -> List[float]:
        """Get OpenAI embedding for text"""
        try:
            # Tokenize and truncate if necessary
            tokens = self.tokenizer.encode(text)
            if len(tokens) > 8192:  # OpenAI limit
                tokens = tokens[:8192]
                text = self.tokenizer.decode(tokens)

            response = self.openai.embeddings.create(
                model="text-embedding-3-small", input=text
            )
            return response.data[0].embedding

        except Exception as e:
            print(f"❌ Embedding failed: {e}")
            return []

    def chunk_code(self, file_path: str, content: str) -> List[CodeChunk]:
        """Split code into meaningful chunks"""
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
        indent_level = 0

        for i, line in enumerate(lines):
            stripped = line.strip()

            # Class detection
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

        # Docstrings as separate chunks
        for i, line in enumerate(lines):
            if '"""' in line or "'''" in line:
                # Extract docstring
                docstring_start = i
                quote_char = '"""' if '"""' in line else "'''"

                for j in range(i + 1, len(lines)):
                    if quote_char in lines[j]:
                        docstring_content = "\n".join(lines[docstring_start : j + 1])
                        chunks.append(
                            CodeChunk(
                                file_path=file_path,
                                content=docstring_content,
                                start_line=docstring_start + 1,
                                end_line=j + 1,
                                chunk_type="docstring",
                                metadata={"file": file_path},
                            )
                        )
                        break

        return chunks

    def get_file_hash(self, file_path: str, content: str) -> str:
        """Generate hash for file content to detect changes"""
        return hashlib.md5(content.encode()).hexdigest()

    async def index_code_from_sitemap(
        self, sitemap_path: str = "memory/code_sitemap.json"
    ) -> int:
        """Index all code from the code mapper sitemap"""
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

                    # Check if file already indexed and unchanged
                    file_hash = self.get_file_hash(file_path, content)
                    existing = (
                        self.supabase.table("code_embeddings")
                        .select("id, file_hash")
                        .eq("file_path", file_path)
                        .execute()
                    )

                    if existing.data and existing.data[0].get("file_hash") == file_hash:
                        print(f"   ⏭️  Skipping unchanged: {Path(file_path).name}")
                        continue

                    # Delete existing embeddings for this file
                    if existing.data:
                        self.supabase.table("code_embeddings").delete().eq(
                            "file_path", file_path
                        ).execute()

                    # Chunk the code
                    chunks = self.chunk_code(file_path, content)
                    print(f"   📝 {Path(file_path).name}: {len(chunks)} chunks")

                    # Index each chunk
                    for chunk in chunks:
                        embedding = self.get_embedding(chunk.content)
                        if embedding:
                            self.supabase.table("code_embeddings").insert(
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

            print(f"✅ Indexed {indexed_files} files, {total_chunks} chunks")
            return total_chunks

        except Exception as e:
            print(f"❌ Failed to index sitemap: {e}")
            return 0

    async def search_code(
        self, query: str, top_k: int = 5, threshold: float = 0.7
    ) -> List[Dict]:
        """Search code using semantic similarity"""
        print(f"🔍 Searching: '{query}'")

        try:
            # Get query embedding
            query_embedding = self.get_embedding(query)
            if not query_embedding:
                return []

            # Search using similarity function
            result = self.supabase.rpc(
                "similarity_search",
                {
                    "query_embedding": query_embedding,
                    "match_threshold": threshold,
                    "match_count": top_k,
                },
            ).execute()

            # Log search
            self.supabase.table("search_history").insert(
                {
                    "query": query,
                    "results": {"count": len(result.data), "threshold": threshold},
                }
            ).execute()

            print(f"   📊 Found {len(result.data)} results")
            return result.data

        except Exception as e:
            print(f"❌ Search failed: {e}")
            return []

    async def get_context_for_query(
        self, query: str, max_context_length: int = 4000
    ) -> str:
        """Get relevant code context for a query"""
        results = await self.search_code(query, top_k=10, threshold=0.6)

        if not results:
            return "No relevant code found."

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

    async def generate_code_summary(self, file_path: str) -> str:
        """Generate AI summary for a specific file"""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read()

            # Get relevant chunks
            results = await self.search_code(
                f"summary of {Path(file_path).name}", top_k=5, threshold=0.5
            )

            context = f"File: {file_path}\n\n"
            context += "Relevant code sections:\n"

            for result in results:
                context += f"- {result['chunk_type']} (lines {result['start_line']}-{result['end_line']})\n"

            # Generate summary using OpenAI
            response = self.openai.chat.completions.create(
                model="gpt-4",
                messages=[
                    {
                        "role": "system",
                        "content": "You are a code analysis expert. Provide concise, accurate summaries of code files.",
                    },
                    {
                        "role": "user",
                        "content": f"Summarize this code file:\n\n{context}\n\nFull content:\n{content[:2000]}...",
                    },
                ],
                max_tokens=500,
                temperature=0.3,
            )

            return response.choices[0].message.content

        except Exception as e:
            print(f"❌ Summary generation failed: {e}")
            return f"Failed to generate summary: {e}"


# CLI interface for easy usage
async def main():
    """CLI interface for Supabase Code RAG"""
    import argparse

    parser = argparse.ArgumentParser(description="Supabase Code RAG System")
    parser.add_argument("action", choices=["setup", "index", "search", "summary"])
    parser.add_argument("--query", help="Search query")
    parser.add_argument("--file", help="File path for summary")
    parser.add_argument(
        "--sitemap", default="memory/code_sitemap.json", help="Sitemap path"
    )

    args = parser.parse_args()

    try:
        rag = SupabaseCodeRAG()

        if args.action == "setup":
            await rag.setup_database()

        elif args.action == "index":
            await rag.index_code_from_sitemap(args.sitemap)

        elif args.action == "search":
            if not args.query:
                print("❌ --query required for search")
                return

            results = await rag.search_code(args.query)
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

        elif args.action == "summary":
            if not args.file:
                print("❌ --file required for summary")
                return

            summary = await rag.generate_code_summary(args.file)
            print(f"\n📝 Summary for {Path(args.file).name}:")
            print("=" * 50)
            print(summary)

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
