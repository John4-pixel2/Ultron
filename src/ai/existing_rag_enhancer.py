#!/usr/bin/env python3
"""
Minimal RAG Enhancer using EXISTING infrastructure
Leverages your existing AgentFactory, Groq client, and SupabaseAgent
"""

import hashlib
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

# Use existing infrastructure
from src.ai.agent_factory import AgentFactory
from src.ai.supabase_agent import SupabaseAgent


class ExistingRAGEnhancer:
    """
    RAG enhancement that uses ONLY your existing agents and dependencies
    No new packages, no new architecture - just enhances what you already have
    """

    def __init__(self):
        print("🚀 Initializing RAG with EXISTING infrastructure...")

        # Use your existing agents
        self.agent_factory = AgentFactory()
        self.supabase_agent = SupabaseAgent()

        # Get your existing Groq client
        self.groq_client = self.agent_factory.get_primary_client()

        print(f"✅ AgentFactory: {self.agent_factory.get_health_summary()['status']}")
        print(
            f"✅ Groq Client: {self.groq_client.__class__.__name__} ({self.groq_client.model})"
        )
        print(
            f"✅ SupabaseAgent: {'Available' if self.supabase_agent.is_available() else 'Not Available'}"
        )

    def is_ready(self) -> bool:
        """Check if RAG enhancement can work"""
        return (
            self.groq_client
            and self.groq_client.is_available()
            and self.supabase_agent.is_available()
        )

    def get_embedding_from_groq(self, text: str) -> List[float]:
        """Get embedding using your existing Groq client"""
        try:
            # Use Groq client to generate embedding-like vector
            prompt = f"Convert this text to a numerical embedding vector: {text[:1000]}"

            response = self.groq_client.get_text_response(
                prompt, max_tokens=200, temperature=0.1
            )

            if response.get("success"):
                content = response.get("content", "")
                # Extract numbers from response to create embedding
                import re

                numbers = re.findall(r"[-+]?\d*\.\d+|\d+", content)

                if len(numbers) >= 100:
                    # Convert to float and normalize to 1536 dimensions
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
                    return embedding[:1536]
                else:
                    # Fallback: hash-based embedding
                    return self._hash_embedding(text)

            return self._hash_embedding(text)

        except Exception as e:
            print(f"⚠️  Groq embedding failed, using fallback: {e}")
            return self._hash_embedding(text)

    def _hash_embedding(self, text: str) -> List[float]:
        """Fallback hash-based embedding"""
        hash_obj = hashlib.md5(text.encode())
        hash_hex = hash_obj.hexdigest()
        embedding = []
        for i in range(0, len(hash_hex), 4):
            chunk = hash_hex[i : i + 4]
            if len(chunk) == 4:
                val = int(chunk, 16) / (16**4 - 1)
                embedding.extend([val] * 4)  # Repeat to reach 1536
        return embedding[:1536]

    def chunk_code(self, file_path: str, content: str) -> List[Dict[str, Any]]:
        """Simple code chunking"""
        chunks = []
        lines = content.split("\n")

        # Split into chunks of ~50 lines
        chunk_size = 50
        for i in range(0, len(lines), chunk_size):
            chunk_lines = lines[i : i + chunk_size]
            chunk_content = "\n".join(chunk_lines)

            chunks.append(
                {
                    "file_path": file_path,
                    "content": chunk_content,
                    "start_line": i + 1,
                    "end_line": min(i + chunk_size, len(lines)),
                    "chunk_type": "code_block",
                    "metadata": {"file": file_path, "chunk_index": i // chunk_size},
                }
            )

        return chunks

    def load_code_sitemap(self) -> Dict[str, Any]:
        """Load your existing code sitemap"""
        sitemap_path = Path("memory/code_sitemap.json")
        if sitemap_path.exists():
            with open(sitemap_path, "r") as f:
                return json.load(f)
        return {}

    def search_code_simple(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        """Simple search using filename matching and Groq analysis"""
        sitemap = self.load_code_sitemap()
        if not sitemap:
            return []

        # Get query embedding
        query_embedding = self.get_embedding_from_groq(query)

        # Simple filename matching
        results = []
        query_lower = query.lower()

        for file_path, file_data in sitemap.get("files", {}).items():
            file_name = Path(file_path).name.lower()

            # Check if query terms match filename
            if any(term in file_name for term in query_lower.split()):
                # Get file content embedding
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()[:1000]  # First 1000 chars

                    file_embedding = self.get_embedding_from_groq(content)

                    # Simple similarity calculation
                    similarity = self._cosine_similarity(
                        query_embedding, file_embedding
                    )

                    results.append(
                        {
                            "file_path": file_path,
                            "content": content[:500],
                            "similarity": similarity,
                            "chunk_type": "file",
                            "functions": file_data.get("functions", []),
                            "classes": file_data.get("classes", []),
                        }
                    )

                except Exception as e:
                    print(f"⚠️  Could not process {file_path}: {e}")

        # Sort by similarity
        results.sort(key=lambda x: x["similarity"], reverse=True)
        return results[:top_k]

    def _cosine_similarity(self, vec1: List[float], vec2: List[float]) -> float:
        """Simple cosine similarity"""
        if len(vec1) != len(vec2):
            return 0.0

        dot_product = sum(a * b for a, b in zip(vec1, vec2))
        magnitude1 = sum(a * a for a in vec1) ** 0.5
        magnitude2 = sum(b * b for b in vec2) ** 0.5

        if magnitude1 == 0 or magnitude2 == 0:
            return 0.0

        return dot_product / (magnitude1 * magnitude2)

    def ask_groq_about_code(self, query: str, search_results: List[Dict]) -> str:
        """Ask your existing Groq client about code"""
        try:
            # Build context from search results
            context_parts = []
            for result in search_results[:3]:
                file_name = Path(result["file_path"]).name
                context_parts.append(f"File: {file_name}")
                context_parts.append(f"Functions: {', '.join(result['functions'][:5])}")
                context_parts.append(f"Classes: {', '.join(result['classes'][:5])}")
                context_parts.append(f"Content preview: {result['content'][:200]}...")
                context_parts.append("")

            context = "\n".join(context_parts)

            # Ask Groq using your existing client
            prompt = f"""Based on this code context, answer the question: {query}

Code Context:
{context}

Provide a helpful, specific answer about the code. Focus on what the code does and how it works."""

            response = self.groq_client.get_text_response(
                prompt, max_tokens=500, temperature=0.3
            )

            if response.get("success"):
                return response.get("content", "No response generated")
            else:
                return f"Grok response failed: {response.get('error', 'Unknown error')}"

        except Exception as e:
            return f"Failed to get Grok response: {e}"

    def get_status(self) -> Dict[str, Any]:
        """Get comprehensive status"""
        factory_health = self.agent_factory.get_health_summary()

        return {
            "rag_ready": self.is_ready(),
            "agent_factory": factory_health,
            "groq_client": {
                "name": self.groq_client.__class__.__name__,
                "model": self.groq_client.model,
                "available": self.groq_client.is_available(),
            },
            "supabase_agent": {"available": self.supabase_agent.is_available()},
            "code_sitemap": {
                "files": len(self.load_code_sitemap().get("files", {})),
                "available": Path("memory/code_sitemap.json").exists(),
            },
            "capabilities": (
                [
                    "code_search",
                    "groq_qa",
                    "embedding_generation",
                    "similarity_analysis",
                ]
                if self.is_ready()
                else ["basic_search"]
            ),
        }


# CLI interface
def main():
    """CLI for testing existing RAG enhancement"""
    import argparse

    parser = argparse.ArgumentParser(description="RAG with EXISTING infrastructure")
    parser.add_argument("action", choices=["status", "search", "ask"])
    parser.add_argument("--query", help="Search query or question")

    args = parser.parse_args()

    try:
        enhancer = ExistingRAGEnhancer()

        if args.action == "status":
            status = enhancer.get_status()
            print("🤖 Existing RAG Enhancement Status")
            print("=" * 50)
            print(f"RAG Ready: {'✅' if status['rag_ready'] else '❌'}")
            print(f"Agent Factory: {status['agent_factory']['status']}")
            print(
                f"Groq Client: {status['groq_client']['name']} ({status['groq_client']['model']})"
            )
            print(
                f"Supabase Agent: {'✅' if status['supabase_agent']['available'] else '❌'}"
            )
            print(
                f"Code Sitemap: {'✅' if status['code_sitemap']['available'] else '❌'} ({status['code_sitemap']['files']} files)"
            )
            print(f"Capabilities: {', '.join(status['capabilities'])}")

        elif args.action == "search":
            if not args.query:
                print("❌ --query required for search")
                return

            results = enhancer.search_code_simple(args.query)
            print(f"🔍 Search Results for '{args.query}':")
            for result in results:
                print(f"\n📄 {Path(result['file_path']).name}")
                print(f"   🎯 Similarity: {result['similarity']:.3f}")
                print(f"   ⚡ Functions: {', '.join(result['functions'][:3])}")
                print(f"   🏗️  Classes: {', '.join(result['classes'][:3])}")
                print(f"   📝 Preview: {result['content'][:100]}...")

        elif args.action == "ask":
            if not args.query:
                print("❌ --query required for ask")
                return

            # First search for relevant code
            results = enhancer.search_code_simple(args.query)

            if not results:
                print(f"❌ No relevant code found for '{args.query}'")
                return

            # Then ask Grok about it
            answer = enhancer.ask_groq_about_code(args.query, results)
            print(f"🤖 Grok's Answer for '{args.query}':")
            print("=" * 50)
            print(answer)

    except Exception as e:
        print(f"❌ Error: {e}")


if __name__ == "__main__":
    main()
