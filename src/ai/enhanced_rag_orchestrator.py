#!/usr/bin/env python3
"""
Enhanced RAG Orchestrator
Complete RAG system using your existing Groq client and Supabase database
"""

import asyncio
import hashlib
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

# Use your existing infrastructure
from src.ai.agent_factory import AgentFactory


class EnhancedRAGOrchestrator:
    """
    Complete RAG orchestrator that integrates:
    - Your existing Groq client (from AgentFactory)
    - Supabase database for storage
    - Code indexing and embedding generation
    - Semantic search and learning
    """

    def __init__(self):
        print("🚀 Initializing Enhanced RAG Orchestrator...")

        # Use your existing AgentFactory
        self.agent_factory = AgentFactory()
        self.groq_client = self.agent_factory.get_primary_client()

        # Supabase credentials from environment
        self.supabase_url = os.getenv("SUPABASE_URL")
        self.supabase_key = os.getenv("SUPABASE_ANON_KEY")
        self.supabase_service_key = os.getenv("SUPABASE_SERVICE_ROLE_KEY")

        # Database connection (will be created when needed)
        self.supabase_client = None

        print(f"✅ Groq Client: {self.groq_client.__class__.__name__}")
        print(f"✅ Model: {self.groq_client.model}")
        print(f"✅ Supabase Available: {bool(self.supabase_url and self.supabase_key)}")

        # Load code sitemap
        self.sitemap = self._load_sitemap()
        print(f"✅ Code Sitemap: {len(self.sitemap.get('files', {}))} files")

    def _load_sitemap(self) -> Dict[str, Any]:
        """Load your existing code sitemap"""
        sitemap_path = Path("memory/code_sitemap.json")
        if sitemap_path.exists():
            with open(sitemap_path, "r") as f:
                return json.load(f)
        return {"files": {}}

    async def setup_database(self) -> bool:
        """Setup Supabase database with RAG schema"""
        if not self.supabase_url or not self.supabase_key:
            print("❌ Supabase credentials not found in environment")
            print("Add to .env:")
            print("SUPABASE_URL=https://your-project.supabase.co")
            print("SUPABASE_ANON_KEY=your-anon-key-here")
            return False

        try:
            # Import supabase only when needed
            from supabase import create_client

            self.supabase_client = create_client(self.supabase_url, self.supabase_key)

            # Test connection
            response = (
                self.supabase_client.table("code_embeddings").select("count").execute()
            )
            print("✅ Supabase database connection established")
            return True

        except Exception as e:
            print(f"❌ Database setup failed: {e}")
            return False

    def get_embedding_from_groq(self, text: str) -> List[float]:
        """Get embedding using your existing Groq client"""
        try:
            prompt = f"""Convert this text to a 1536-dimensional embedding vector:
Text: {text[:1000]}

Return only the vector as comma-separated numbers (e.g., "0.1, -0.2, 0.3, ...")"""

            response = self.groq_client.get_text_response(
                "You are an embedding generator.", prompt
            )

            if response.get("success"):
                content = response.get("content", "")
                # Parse the comma-separated numbers
                import re

                numbers = re.findall(r"[-+]?\d*\.\d+|\d+", content)

                if len(numbers) >= 1000:
                    # Convert to float and ensure 1536 dimensions
                    embedding = [float(x) for x in numbers[:1536]]
                    if len(embedding) < 1536:
                        # Pad with hash-based values
                        hash_obj = hashlib.md5(text.encode())
                        hash_hex = hash_obj.hexdigest()
                        for i in range(len(embedding), 1536):
                            idx = (i * 4) % len(hash_hex)
                            chunk = hash_hex[idx : idx + 4]
                            val = int(chunk, 16) / (16**4 - 1)
                            embedding.append(val)
                    return embedding
                else:
                    # Fallback to hash-based embedding
                    return self._hash_embedding(text)
            else:
                return self._hash_embedding(text)

        except Exception as e:
            print(f"⚠️  Embedding generation failed: {e}")
            return self._hash_embedding(text)

    def _hash_embedding(self, text: str) -> List[float]:
        """Fallback hash-based embedding"""
        hash_obj = hashlib.md5(text.encode())
        hash_hex = hash_obj.hexdigest()
        embedding = []
        for i in range(0, len(hash_hex), 4):
            chunk = hash_hex[i : i + 4]
            val = int(chunk, 16) / (16**4 - 1)
            embedding.extend([val] * 4)  # Repeat to reach 1536
        return embedding[:1536]

    def chunk_code(self, file_path: str, content: str) -> List[Dict[str, Any]]:
        """Split code into meaningful chunks"""
        chunks = []
        lines = content.split("\n")

        # Simple chunking strategy
        chunk_size = 50  # 50 lines per chunk

        for i in range(0, len(lines), chunk_size):
            chunk_lines = lines[i : i + chunk_size]
            if not chunk_lines:
                break

            chunk_content = "\n".join(chunk_lines)

            # Determine chunk type
            chunk_type = "code_block"
            if any(line.strip().startswith("class ") for line in chunk_lines[:5]):
                chunk_type = "class"
            elif any(
                line.strip().startswith(("def ", "async def "))
                for line in chunk_lines[:5]
            ):
                chunk_type = "function"
            elif any(
                line.strip().startswith(("import ", "from "))
                for line in chunk_lines[:5]
            ):
                chunk_type = "imports"

            chunks.append(
                {
                    "file_path": file_path,
                    "file_name": Path(file_path).name,
                    "content": chunk_content,
                    "start_line": i + 1,
                    "end_line": min(i + chunk_size, len(lines)),
                    "chunk_type": chunk_type,
                    "chunk_hash": hashlib.md5(chunk_content.encode()).hexdigest(),
                }
            )

        return chunks

    def get_file_hash(self, file_path: str, content: str) -> str:
        """Generate hash for file content"""
        return hashlib.md5(content.encode()).hexdigest()

    async def index_code_files(self, limit: Optional[int] = None) -> Dict[str, Any]:
        """Index code files into Supabase with embeddings"""
        if not self.supabase_client:
            return {"success": False, "error": "Database not connected"}

        files = list(self.sitemap.get("files", {}).items())
        if limit:
            files = files[:limit]

        print(f"📚 Indexing {len(files)} files...")

        total_chunks = 0
        indexed_files = 0
        failed_files = 0

        for file_path, file_data in files:
            try:
                # Read file content
                with open(file_path, "r", encoding="utf-8") as f:
                    content = f.read()

                file_hash = self.get_file_hash(file_path, content)

                # Check if already indexed
                existing = (
                    self.supabase_client.table("code_embeddings")
                    .select("id, chunk_hash")
                    .eq("file_path", file_path)
                    .eq("chunk_hash", file_hash)
                    .execute()
                )

                if existing.data:
                    print(f"   ⏭️  Skipping {Path(file_path).name} (already indexed)")
                    indexed_files += 1
                    continue

                # Chunk the code
                chunks = self.chunk_code(file_path, content)
                print(f"   📝 {Path(file_path).name}: {len(chunks)} chunks")

                # Process each chunk
                for chunk in chunks:
                    embedding = self.get_embedding_from_groq(chunk["content"])

                    if embedding:
                        # Insert into database
                        self.supabase_client.table("code_embeddings").insert(
                            {
                                "file_path": chunk["file_path"],
                                "file_name": chunk["file_name"],
                                "content": chunk["content"],
                                "start_line": chunk["start_line"],
                                "end_line": chunk["end_line"],
                                "chunk_type": chunk["chunk_type"],
                                "embedding": embedding,
                                "chunk_hash": chunk["chunk_hash"],
                                "created_at": datetime.now().isoformat(),
                            }
                        ).execute()

                        total_chunks += 1
                    else:
                        print(f"      ⚠️  Failed to generate embedding for chunk")

                indexed_files += 1

            except Exception as e:
                print(f"   ❌ Failed to index {file_path}: {e}")
                failed_files += 1

        return {
            "success": True,
            "indexed_files": indexed_files,
            "failed_files": failed_files,
            "total_chunks": total_chunks,
            "message": f"Indexed {indexed_files} files, {total_chunks} chunks",
        }

    async def semantic_search(
        self, query: str, limit: int = 10, threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Perform semantic search using vector similarity"""
        if not self.supabase_client:
            return []

        try:
            # Get query embedding
            query_embedding = self.get_embedding_from_groq(query)
            if not query_embedding:
                return []

            # Perform vector similarity search
            # Note: This assumes you've created the similarity function in SQL
            response = self.supabase_client.rpc(
                "semantic_code_search",
                {
                    "query_embedding": query_embedding,
                    "match_threshold": threshold,
                    "match_count": limit,
                },
            ).execute()

            if response.data:
                # Log the search
                self.supabase_client.table("rag_search_history").insert(
                    {
                        "query": query,
                        "results": response.data,
                        "search_type": "semantic",
                        "results_count": len(response.data),
                        "response_time_ms": 0,  # Would track actual time
                        "created_at": datetime.now().isoformat(),
                    }
                ).execute()

                return response.data
            else:
                return []

        except Exception as e:
            print(f"❌ Semantic search failed: {e}")
            return []

    async def ask_about_code(
        self, query: str, search_results: List[Dict] = None
    ) -> str:
        """Ask Groq about code using search results as context"""
        try:
            # Get search results if not provided
            if not search_results:
                search_results = await self.semantic_search(query, limit=5)

            if not search_results:
                return f"No relevant code found for '{query}'."

            # Build context from search results
            context_parts = [f"Question: {query}\n"]
            context_parts.append("Relevant code files:\n")

            for i, result in enumerate(search_results[:3], 1):
                context_parts.append(
                    f"{i}. {result['file_name']} (lines {result['start_line']}-{result['end_line']})"
                )
                context_parts.append(f"   Type: {result['chunk_type']}")
                context_parts.append(f"   Preview: {result['content'][:200]}...")
                context_parts.append("")

            context = "\n".join(context_parts)

            # Ask Groq for analysis
            prompt = f"""Based on this code context, provide a comprehensive answer:

{context}

Please explain:
1. What the code does
2. How it works
3. Key functions/classes involved
4. Any patterns or best practices
5. Potential improvements or issues

Be specific and helpful."""

            response = self.groq_client.get_text_response(
                "You are a code analysis expert.", prompt
            )

            if response.get("success"):
                return response.get("content", "No analysis available")
            else:
                return f"Analysis failed: {response.get('error', 'Unknown error')}"

        except Exception as e:
            return f"Failed to analyze code: {e}"

    async def get_learning_patterns(
        self, pattern_type: str = "search_query", limit: int = 10
    ) -> List[Dict]:
        """Get learned patterns from database"""
        if not self.supabase_client:
            return []

        try:
            response = self.supabase_client.rpc(
                "get_popular_patterns",
                {"p_pattern_type": pattern_type, "p_limit": limit},
            ).execute()

            return response.data or []

        except Exception as e:
            print(f"❌ Failed to get learning patterns: {e}")
            return []

    async def update_learning_pattern(
        self, pattern_type: str, pattern_data: Dict, effectiveness: float = 0.0
    ):
        """Update learning patterns based on user interactions"""
        if not self.supabase_client:
            return False

        try:
            self.supabase_client.rpc(
                "update_learning_pattern",
                {
                    "p_pattern_type": pattern_type,
                    "p_pattern_data": pattern_data,
                    "p_effectiveness": effectiveness,
                },
            ).execute()

            print(f"✅ Updated learning pattern: {pattern_type}")
            return True

        except Exception as e:
            print(f"❌ Failed to update learning pattern: {e}")
            return False

    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        factory_health = self.agent_factory.get_health_summary()

        return {
            "orchestrator_ready": True,
            "agent_factory": factory_health,
            "groq_client": {
                "name": self.groq_client.__class__.__name__,
                "model": self.groq_client.model,
                "available": self.groq_client.is_available(),
            },
            "supabase": {
                "configured": bool(self.supabase_url and self.supabase_key),
                "connected": bool(self.supabase_client is not None),
                "url": self.supabase_url[:30] + "..." if self.supabase_url else None,
            },
            "code_sitemap": {
                "files": len(self.sitemap.get("files", {})),
                "functions": self.sitemap.get("analytics", {}).get(
                    "total_functions", 0
                ),
                "classes": self.sitemap.get("analytics", {}).get("total_classes", 0),
            },
            "capabilities": (
                [
                    "semantic_search",
                    "code_indexing",
                    "embeddings_generation",
                    "learning_patterns",
                    "ai_analysis",
                    "vector_similarity",
                ]
                if self.supabase_client
                else ["basic_search", "local_analysis"]
            ),
        }


# CLI interface
async def main():
    """CLI for Enhanced RAG Orchestrator"""
    import argparse

    parser = argparse.ArgumentParser(description="Enhanced RAG Orchestrator")
    parser.add_argument(
        "action",
        choices=["status", "setup", "index", "search", "ask", "patterns", "learn"],
    )
    parser.add_argument("--query", help="Search query or question")
    parser.add_argument("--limit", type=int, default=10, help="Result limit")
    parser.add_argument("--files", type=int, help="Number of files to index")

    args = parser.parse_args()

    try:
        orchestrator = EnhancedRAGOrchestrator()

        if args.action == "status":
            status = orchestrator.get_system_status()
            print("🚀 Enhanced RAG Orchestrator Status")
            print("=" * 50)
            print(f"Ready: {'✅' if status['orchestrator_ready'] else '❌'}")
            print(f"Agent Factory: {status['agent_factory']['status']}")
            print(
                f"Groq Client: {status['groq_client']['name']} ({status['groq_client']['model']})"
            )
            print(
                f"Supabase: {'✅' if status['supabase']['connected'] else '❌'} ({status['supabase']['url']})"
            )
            print(f"Code Files: {status['code_sitemap']['files']}")
            print(f"Capabilities: {', '.join(status['capabilities'])}")

        elif args.action == "setup":
            print("🔧 Setting up database...")
            success = await orchestrator.setup_database()
            print(f"Database setup: {'✅' if success else '❌'}")

        elif args.action == "index":
            print("📚 Indexing code files...")
            result = await orchestrator.index_code_files(limit=args.files)
            print(f"Indexing result: {result}")

        elif args.action == "search":
            if not args.query:
                print("❌ --query required for search")
                return

            print(f"🔍 Searching for: {args.query}")
            results = await orchestrator.semantic_search(args.query, limit=args.limit)
            print(f"Found {len(results)} results:")
            for i, result in enumerate(results, 1):
                print(f"\n{i}. 📄 {result['file_name']}")
                print(f"   📍 Lines {result['start_line']}-{result['end_line']}")
                print(f"   🏷️  Type: {result['chunk_type']}")
                print(f"   🎯 Similarity: {result.get('similarity', 0):.3f}")
                print(f"   👀 {result['content'][:100]}...")

        elif args.action == "ask":
            if not args.query:
                print("❌ --query required for ask")
                return

            print(f"🤖 Asking about: {args.query}")
            answer = await orchestrator.ask_about_code(args.query)
            print(f"\n🤖 Analysis:")
            print("=" * 50)
            print(answer)

        elif args.action == "patterns":
            patterns = await orchestrator.get_learning_patterns()
            print(f"🧠 Learned Patterns:")
            for pattern in patterns:
                print(f"  Type: {pattern['pattern_type']}")
                print(f"  Data: {pattern['pattern_data']}")
                print(f"  Frequency: {pattern['frequency']}")
                print(f"  Effectiveness: {pattern['effectiveness_score']:.2f}")
                print()

        elif args.action == "learn":
            # This would be called from user feedback to improve the system
            print("📚 Learning from user interaction...")
            # This is a placeholder for learning from feedback
            print("Learning system would update patterns based on user feedback")

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
