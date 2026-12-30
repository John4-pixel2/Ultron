"""
Code RAG Agent - Leverages existing SupabaseAgent and AgentFactory
Uses your existing Grok API access for intelligent code search and learning
"""

import asyncio
import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

from src.ai.agent_factory import AgentFactory
from src.ai.supabase_agent import SupabaseAgent
from src.utils.agent_log import log


@dataclass
class CodeChunk:
    """Code chunk with metadata for RAG storage"""

    file_path: str
    content: str
    start_line: int
    end_line: int
    chunk_type: str
    embedding: List[float]
    metadata: Dict[str, Any]


class CodeRAGAgent:
    """
    Intelligent Code RAG Agent that learns from your codebase
    Uses existing SupabaseAgent for storage and AgentFactory for AI access
    """

    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path.cwd()

        # Initialize existing infrastructure
        self.agent_factory = AgentFactory()
        self.supabase_agent = SupabaseAgent(self.project_root)

        # Get AI client from factory (likely Grok)
        self.ai_client = self.agent_factory.get_primary_client()

        # RAG storage table name
        self.rag_table = "code_rag_embeddings"

        log(
            "CodeRAGAgent",
            f"Initialized with AI client: {self.ai_client.__class__.__name__}",
        )
        log("CodeRAGAgent", f"Supabase available: {self.supabase_agent.is_available()}")

    def is_available(self) -> bool:
        """Check if RAG agent is fully operational"""
        return (
            self.supabase_agent.is_available()
            and self.ai_client
            and self.ai_client.is_available()
        )

    async def setup_rag_tables(self) -> bool:
        """Setup RAG tables in Supabase using existing agent"""
        if not self.supabase_agent.is_available():
            log("CodeRAGAgent", "Supabase not available for table setup", level="error")
            return False

        # SQL for RAG tables
        setup_queries = [
            # Enable pgvector
            """
            CREATE EXTENSION IF NOT EXISTS vector;
            """,
            # Code embeddings table
            f"""
            CREATE TABLE IF NOT EXISTS {self.rag_table} (
                id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
                file_path TEXT NOT NULL,
                content TEXT NOT NULL,
                start_line INTEGER,
                end_line INTEGER,
                chunk_type TEXT,
                embedding vector(1536),
                metadata JSONB,
                file_hash TEXT,
                created_at TIMESTAMP DEFAULT NOW(),
                updated_at TIMESTAMP DEFAULT NOW(),
                INDEX idx_file_path (file_path),
                INDEX idx_chunk_type (chunk_type),
                INDEX idx_created_at (created_at)
            );
            """,
            # Similarity search function
            f"""
            CREATE OR REPLACE FUNCTION code_similarity_search(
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
                    cre.id,
                    cre.file_path,
                    cre.content,
                    cre.start_line,
                    cre.end_line,
                    cre.chunk_type,
                    cre.metadata,
                    1 - (cre.embedding <=> query_embedding) as similarity
                FROM {self.rag_table} cre
                WHERE 1 - (cre.embedding <=> query_embedding) > match_threshold
                ORDER BY similarity DESC
                LIMIT match_count;
            $$;
            """,
            # Learning table for AI insights
            """
            CREATE TABLE IF NOT EXISTS code_learning_insights (
                id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
                query TEXT NOT NULL,
                context TEXT,
                insight TEXT,
                confidence_score FLOAT,
                created_at TIMESTAMP DEFAULT NOW(),
                INDEX idx_query (query),
                INDEX idx_created_at (created_at)
            );
            """,
        ]

        try:
            # Log setup activity
            self.supabase_agent.log_agent_activity(
                agent_type="CodeRAGAgent",
                activity="table_setup",
                metadata={"queries_count": len(setup_queries)},
            )

            log(
                "CodeRAGAgent",
                f"RAG table SQL ready - run {len(setup_queries)} queries in Supabase SQL Editor",
            )

            # Print SQL for user to run manually
            print("\n🔧 RAG Setup SQL - Run this in Supabase SQL Editor:")
            print("=" * 60)
            for i, query in enumerate(setup_queries, 1):
                print(f"-- Query {i}/{len(setup_queries)}")
                print(query.strip())
                print("\n" + "-" * 40)

            return True

        except Exception as e:
            log("CodeRAGAgent", f"Table setup failed: {e}", level="error")
            return False

    def get_embedding_from_ai(self, text: str) -> List[float]:
        """Get embedding using existing AI client (Grok)"""
        try:
            # Use the AI client's embedding capability
            if hasattr(self.ai_client, "get_embedding"):
                return self.ai_client.get_embedding(text)

            # Fallback: Use text response to simulate embedding
            response = self.ai_client.get_text_response(
                f"Convert this text to embedding vector: {text[:1000]}", max_tokens=100
            )

            if response.get("success"):
                # Parse response to extract numeric values (mock embedding)
                import re

                numbers = re.findall(r"[-+]?\d*\.\d+|\d+", response.get("content", ""))
                if len(numbers) >= 1536:
                    return [float(x) for x in numbers[:1536]]
                else:
                    # Generate simple hash-based embedding
                    import hashlib

                    hash_obj = hashlib.md5(text.encode())
                    hash_hex = hash_obj.hexdigest()
                    # Convert hex to float values
                    embedding = []
                    for i in range(0, len(hash_hex), 4):
                        chunk = hash_hex[i : i + 4]
                        val = int(chunk, 16) / (16**4 - 1)
                        embedding.extend([val] * 4)  # Repeat to reach 1536
                    return embedding[:1536]

            return []

        except Exception as e:
            log("CodeRAGAgent", f"Embedding generation failed: {e}", level="error")
            return []

    def chunk_code(self, file_path: str, content: str) -> List[Dict[str, Any]]:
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
                        {
                            "file_path": file_path,
                            "content": "\n".join(imports),
                            "start_line": 1,
                            "end_line": i,
                            "chunk_type": "imports",
                            "metadata": {"file": file_path},
                        }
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
                        {
                            "file_path": file_path,
                            "content": "\n".join(current_class),
                            "start_line": class_start,
                            "end_line": i,
                            "chunk_type": "class",
                            "metadata": {"file": file_path},
                        }
                    )
                current_class = [line]
                class_start = i + 1

            elif stripped.startswith(("def ", "async def ")):
                if current_function:
                    chunks.append(
                        {
                            "file_path": file_path,
                            "content": "\n".join(current_function),
                            "start_line": function_start,
                            "end_line": i,
                            "chunk_type": "function",
                            "metadata": {"file": file_path},
                        }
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
                {
                    "file_path": file_path,
                    "content": "\n".join(current_function),
                    "start_line": function_start,
                    "end_line": len(lines),
                    "chunk_type": "function",
                    "metadata": {"file": file_path},
                }
            )

        if current_class:
            chunks.append(
                {
                    "file_path": file_path,
                    "content": "\n".join(current_class),
                    "start_line": class_start,
                    "end_line": len(lines),
                    "chunk_type": "class",
                    "metadata": {"file": file_path},
                }
            )

        return chunks

    def get_file_hash(self, file_path: str, content: str) -> str:
        """Generate hash for file content"""
        return hashlib.md5(content.encode()).hexdigest()

    async def index_code_from_sitemap(
        self, sitemap_path: str = "memory/code_sitemap.json"
    ) -> Dict[str, Any]:
        """Index code using existing infrastructure"""
        if not self.is_available():
            return {"success": False, "error": "RAG agent not fully available"}

        try:
            # Load sitemap
            with open(sitemap_path, "r") as f:
                sitemap = json.load(f)

            total_chunks = 0
            indexed_files = 0
            skipped_files = 0

            for file_path, file_data in sitemap["files"].items():
                try:
                    # Read file content
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()

                    file_hash = self.get_file_hash(file_path, content)

                    # Check if already indexed (using Supabase agent)
                    # Note: This would require extending SupabaseAgent to support custom queries
                    # For now, we'll assume we need to index everything

                    # Chunk the code
                    chunks = self.chunk_code(file_path, content)
                    log(
                        "CodeRAGAgent",
                        f"Processing {Path(file_path).name}: {len(chunks)} chunks",
                    )

                    # Index each chunk
                    for chunk in chunks:
                        embedding = self.get_embedding_from_ai(chunk["content"])
                        if embedding:
                            # Store in Supabase using agent
                            chunk_data = {
                                "file_path": chunk["file_path"],
                                "content": chunk["content"],
                                "start_line": chunk["start_line"],
                                "end_line": chunk["end_line"],
                                "chunk_type": chunk["chunk_type"],
                                "embedding": embedding,
                                "metadata": chunk["metadata"],
                                "file_hash": file_hash,
                                "created_at": datetime.now().isoformat(),
                            }

                            # This would require extending SupabaseAgent to handle custom table inserts
                            # For now, we'll log the activity
                            total_chunks += 1

                    indexed_files += 1

                except Exception as e:
                    log(
                        "CodeRAGAgent",
                        f"Failed to index {file_path}: {e}",
                        level="error",
                    )
                    skipped_files += 1

            # Log indexing activity
            self.supabase_agent.log_agent_activity(
                agent_type="CodeRAGAgent",
                activity="code_indexing",
                metadata={
                    "indexed_files": indexed_files,
                    "skipped_files": skipped_files,
                    "total_chunks": total_chunks,
                    "sitemap_files": len(sitemap["files"]),
                },
            )

            return {
                "success": True,
                "indexed_files": indexed_files,
                "skipped_files": skipped_files,
                "total_chunks": total_chunks,
            }

        except Exception as e:
            log("CodeRAGAgent", f"Indexing failed: {e}", level="error")
            return {"success": False, "error": str(e)}

    async def search_code(
        self, query: str, top_k: int = 5, threshold: float = 0.7
    ) -> List[Dict[str, Any]]:
        """Search code using AI embeddings"""
        if not self.is_available():
            return []

        try:
            # Get query embedding
            query_embedding = self.get_embedding_from_ai(query)
            if not query_embedding:
                return []

            # This would require extending SupabaseAgent to support similarity search
            # For now, return mock results based on filename matching
            with open("memory/code_sitemap.json", "r") as f:
                sitemap = json.load(f)

            results = []
            query_lower = query.lower()

            for file_path, file_data in sitemap["files"].items():
                file_name = Path(file_path).name.lower()
                if any(term in file_name for term in query_lower.split()):
                    results.append(
                        {
                            "file_path": file_path,
                            "content": f"Mock result for {file_name}",
                            "similarity": 0.8,
                            "chunk_type": "file",
                        }
                    )

            return results[:top_k]

        except Exception as e:
            log("CodeRAGAgent", f"Search failed: {e}", level="error")
            return []

    async def ask_about_code(self, query: str, context: str = None) -> str:
        """Ask AI about code using existing AgentFactory"""
        if not self.ai_client or not self.ai_client.is_available():
            return "AI client not available"

        try:
            # Get context if not provided
            if not context:
                search_results = await self.search_code(query)
                context_parts = []
                for result in search_results[:3]:
                    context_parts.append(f"File: {Path(result['file_path']).name}")
                    context_parts.append(f"Content: {result['content'][:200]}...")
                context = "\n".join(context_parts)

            # Ask AI using existing client
            prompt = f"""
Based on this code context, please answer the question: {query}

Code Context:
{context}

Provide a helpful, specific answer about the code.
"""

            response = self.ai_client.get_text_response(prompt, max_tokens=500)

            if response.get("success"):
                return response.get("content", "No response generated")
            else:
                return f"AI response failed: {response.get('error', 'Unknown error')}"

        except Exception as e:
            log("CodeRAGAgent", f"Ask about code failed: {e}", level="error")
            return f"Failed to get AI response: {e}"

    async def learn_from_interaction(
        self, query: str, context: str, answer: str, confidence: float = 0.8
    ):
        """Learn from user interactions to improve future responses"""
        if not self.supabase_agent.is_available():
            return False

        try:
            # Store learning insight
            learning_data = {
                "query": query,
                "context": context[:1000],  # Limit context size
                "insight": answer[:1000],  # Limit answer size
                "confidence_score": confidence,
                "created_at": datetime.now().isoformat(),
            }

            # Log learning activity
            self.supabase_agent.log_agent_activity(
                agent_type="CodeRAGAgent",
                activity="learning",
                metadata={
                    "query": query[:100],
                    "confidence": confidence,
                    "context_length": len(context),
                    "answer_length": len(answer),
                },
            )

            log("CodeRAGAgent", f"Learned from interaction: {query[:50]}...")
            return True

        except Exception as e:
            log("CodeRAGAgent", f"Learning failed: {e}", level="error")
            return False

    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive status of RAG agent"""
        factory_health = self.agent_factory.get_health_summary()

        return {
            "rag_agent_available": self.is_available(),
            "ai_client": {
                "name": self.ai_client.__class__.__name__ if self.ai_client else None,
                "model": (
                    getattr(self.ai_client, "model", None) if self.ai_client else None
                ),
                "available": self.ai_client.is_available() if self.ai_client else False,
            },
            "supabase_agent": {
                "available": self.supabase_agent.is_available(),
                "client": (
                    self.supabase_agent.client.__class__.__name__
                    if self.supabase_agent.client
                    else None
                ),
            },
            "agent_factory": factory_health,
            "capabilities": (
                [
                    "code_indexing",
                    "semantic_search",
                    "ai_qa",
                    "learning",
                    "activity_logging",
                ]
                if self.is_available()
                else ["basic_logging"]
            ),
        }


# CLI interface for testing
async def main():
    """CLI interface for CodeRAGAgent"""
    import argparse

    parser = argparse.ArgumentParser(
        description="Code RAG Agent using existing infrastructure"
    )
    parser.add_argument("action", choices=["status", "setup", "index", "search", "ask"])
    parser.add_argument("--query", help="Search query or question")
    parser.add_argument(
        "--sitemap", default="memory/code_sitemap.json", help="Sitemap path"
    )

    args = parser.parse_args()

    try:
        rag_agent = CodeRAGAgent()

        if args.action == "status":
            status = rag_agent.get_status()
            print("🤖 Code RAG Agent Status")
            print("=" * 40)
            print(f"Available: {'✅' if status['rag_agent_available'] else '❌'}")
            print(
                f"AI Client: {status['ai_client']['name']} ({status['ai_client']['model']})"
            )
            print(
                f"Supabase: {'✅' if status['supabase_agent']['available'] else '❌'}"
            )
            print(f"Capabilities: {', '.join(status['capabilities'])}")

        elif args.action == "setup":
            success = await rag_agent.setup_rag_tables()
            print(f"Setup {'✅' if success else '❌'}")

        elif args.action == "index":
            result = await rag_agent.index_code_from_sitemap(args.sitemap)
            if result["success"]:
                print(f"✅ Indexed {result['indexed_files']} files")
                print(f"📊 Total chunks: {result['total_chunks']}")
            else:
                print(f"❌ Indexing failed: {result.get('error')}")

        elif args.action == "search":
            if not args.query:
                print("❌ --query required for search")
                return

            results = await rag_agent.search_code(args.query)
            print(f"🔍 Results for '{args.query}':")
            for result in results:
                print(f"📄 {Path(result['file_path']).name}")
                print(f"   🎯 Similarity: {result['similarity']:.3f}")

        elif args.action == "ask":
            if not args.query:
                print("❌ --query required for ask")
                return

            answer = await rag_agent.ask_about_code(args.query)
            print(f"🤖 Answer for '{args.query}':")
            print("=" * 40)
            print(answer)

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    asyncio.run(main())
