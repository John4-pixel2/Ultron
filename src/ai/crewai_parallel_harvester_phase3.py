#!/usr/bin/env python3
"""
CrewAI Parallel Harvester - Phase 3: Optimization

Adds adaptive load balancing, caching strategies, and performance monitoring
to the intelligence-enhanced parallel harvester.
"""

import asyncio
import json
import logging
import sys
import time
from collections import defaultdict, deque
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import Phase 2 intelligence
try:
    from src.ai.crewai_parallel_harvester_phase2 import (
        ContentAnalysis,
        CrewAIHarvesterIntelligence,
        KnowledgeSynthesis,
        QualityAssessment,
    )
except ImportError:
    print("⚠️  Phase 2 not available - using fallback")

    # Create minimal fallback
    class CrewAIHarvesterIntelligence:
        def __init__(self, project_root):
            pass


@dataclass
class PerformanceMetrics:
    """Performance monitoring metrics."""

    timestamp: datetime
    batch_id: str
    sources_processed: int
    successful: int
    failed: int
    execution_time: float
    memory_usage: float
    cpu_usage: float
    cache_hit_rate: float
    load_balance_score: float


@dataclass
class CacheEntry:
    """Cache entry for harvested content."""

    url: str
    content: str
    analysis: Optional[ContentAnalysis]
    timestamp: datetime
    ttl: int = 3600  # 1 hour default
    access_count: int = 0


@dataclass
class LoadBalancingMetrics:
    """Load balancing metrics."""

    agent_name: str
    current_load: int
    max_capacity: int
    avg_response_time: float
    success_rate: float
    last_updated: datetime


class AdaptiveCache:
    """Adaptive caching system for harvested content."""

    def __init__(self, max_size: int = 1000):
        self.cache = {}
        self.access_order = deque()
        self.max_size = max_size
        self.hits = 0
        self.misses = 0

    def get(self, url: str) -> Optional[CacheEntry]:
        """Get content from cache."""
        if url in self.cache:
            entry = self.cache[url]

            # Check TTL
            if time.time() - entry.timestamp.timestamp() > entry.ttl:
                self._remove(url)
                self.misses += 1
                return None

            # Update access
            entry.access_count += 1
            self._move_to_end(url)
            self.hits += 1
            return entry

        self.misses += 1
        return None

    def put(
        self,
        url: str,
        content: str,
        analysis: Optional[ContentAnalysis] = None,
        ttl: int = 3600,
    ):
        """Put content in cache."""
        # Remove oldest if at capacity
        if len(self.cache) >= self.max_size:
            oldest_url = self.access_order.popleft()
            del self.cache[oldest_url]

        entry = CacheEntry(
            url=url,
            content=content,
            analysis=analysis,
            timestamp=datetime.now(),
            ttl=ttl,
        )

        self.cache[url] = entry
        self.access_order.append(url)

    def _remove(self, url: str):
        """Remove URL from cache."""
        if url in self.cache:
            del self.cache[url]
            if url in self.access_order:
                self.access_order.remove(url)

    def _move_to_end(self, url: str):
        """Move URL to end of access order."""
        if url in self.access_order:
            self.access_order.remove(url)
            self.access_order.append(url)

    def get_hit_rate(self) -> float:
        """Get cache hit rate."""
        total = self.hits + self.misses
        return self.hits / total if total > 0 else 0.0

    def get_stats(self) -> Dict[str, Any]:
        """Get cache statistics."""
        return {
            "size": len(self.cache),
            "max_size": self.max_size,
            "hits": self.hits,
            "misses": self.misses,
            "hit_rate": self.get_hit_rate(),
            "utilization": len(self.cache) / self.max_size,
        }


class LoadBalancer:
    """Adaptive load balancer for harvesting agents."""

    def __init__(self):
        self.agents = {}
        self.performance_history = defaultdict(list)
        self.load_threshold = 0.8

    def register_agent(self, name: str, max_capacity: int = 5):
        """Register a harvesting agent."""
        self.agents[name] = LoadBalancingMetrics(
            agent_name=name,
            current_load=0,
            max_capacity=max_capacity,
            avg_response_time=0.0,
            success_rate=1.0,
            last_updated=datetime.now(),
        )

    def select_agent(self, source_type: str) -> str:
        """Select best agent for source type."""
        available_agents = [
            name
            for name, metrics in self.agents.items()
            if metrics.current_load < metrics.max_capacity * self.load_threshold
        ]

        if not available_agents:
            # All agents busy, select least loaded
            return min(self.agents.keys(), key=lambda x: self.agents[x].current_load)

        # Select agent with best performance
        best_agent = min(available_agents, key=lambda x: self._calculate_score(x))

        # Update load
        self.agents[best_agent].current_load += 1

        return best_agent

    def _calculate_score(self, agent_name: str) -> float:
        """Calculate performance score for agent."""
        metrics = self.agents[agent_name]

        # Lower score is better
        load_score = metrics.current_load / metrics.max_capacity
        response_score = metrics.avg_response_time / 10.0  # Normalize to 10s
        success_score = 1.0 - metrics.success_rate

        return load_score + response_score + success_score

    def update_performance(self, agent_name: str, response_time: float, success: bool):
        """Update agent performance metrics."""
        if agent_name in self.agents:
            metrics = self.agents[agent_name]

            # Decrease load
            metrics.current_load = max(0, metrics.current_load - 1)

            # Update performance history
            self.performance_history[agent_name].append(
                {
                    "response_time": response_time,
                    "success": success,
                    "timestamp": datetime.now(),
                }
            )

            # Keep only recent history (last 50 operations)
            if len(self.performance_history[agent_name]) > 50:
                self.performance_history[agent_name].pop(0)

            # Calculate new averages
            recent = self.performance_history[agent_name][-10:]  # Last 10 operations
            if recent:
                metrics.avg_response_time = sum(
                    r["response_time"] for r in recent
                ) / len(recent)
                metrics.success_rate = sum(1 for r in recent if r["success"]) / len(
                    recent
                )

            metrics.last_updated = datetime.now()

    def get_load_balance_score(self) -> float:
        """Calculate overall load balance score."""
        if not self.agents:
            return 1.0

        loads = [m.current_load / m.max_capacity for m in self.agents.values()]
        avg_load = sum(loads) / len(loads)

        # Perfect balance is when all agents have equal load
        variance = sum((load - avg_load) ** 2 for load in loads) / len(loads)

        # Lower variance = better balance
        return max(0.0, 1.0 - variance)


class PerformanceMonitor:
    """Performance monitoring system."""

    def __init__(self, max_history: int = 1000):
        self.metrics_history = deque(maxlen=max_history)
        self.alerts = []
        self.thresholds = {
            "max_response_time": 30.0,
            "min_success_rate": 0.8,
            "max_memory_usage": 0.9,
            "min_cache_hit_rate": 0.3,
        }

    def record_metrics(self, metrics: PerformanceMetrics):
        """Record performance metrics."""
        self.metrics_history.append(metrics)

        # Check for alerts
        self._check_alerts(metrics)

    def _check_alerts(self, metrics: PerformanceMetrics):
        """Check for performance alerts."""
        if metrics.execution_time > self.thresholds["max_response_time"]:
            self._create_alert(
                "HIGH_RESPONSE_TIME",
                f"Batch {metrics.batch_id} took {metrics.execution_time:.2f}s",
            )

        success_rate = metrics.successful / max(1, metrics.sources_processed)
        if success_rate < self.thresholds["min_success_rate"]:
            self._create_alert(
                "LOW_SUCCESS_RATE",
                f"Batch {metrics.batch_id} success rate: {success_rate:.2f}",
            )

        if metrics.memory_usage > self.thresholds["max_memory_usage"]:
            self._create_alert(
                "HIGH_MEMORY_USAGE", f"Memory usage: {metrics.memory_usage:.2f}"
            )

        if metrics.cache_hit_rate < self.thresholds["min_cache_hit_rate"]:
            self._create_alert(
                "LOW_CACHE_HIT_RATE", f"Cache hit rate: {metrics.cache_hit_rate:.2f}"
            )

    def _create_alert(self, alert_type: str, message: str):
        """Create performance alert."""
        alert = {
            "type": alert_type,
            "message": message,
            "timestamp": datetime.now(),
            "severity": "WARNING",
        }
        self.alerts.append(alert)

        # Keep only recent alerts
        if len(self.alerts) > 100:
            self.alerts.pop(0)

        logging.warning(f"🚨 PERFORMANCE ALERT: {alert_type} - {message}")

    def get_performance_summary(self) -> Dict[str, Any]:
        """Get performance summary."""
        if not self.metrics_history:
            return {}

        recent_metrics = list(self.metrics_history)[-10:]  # Last 10 batches

        avg_response_time = sum(m.execution_time for m in recent_metrics) / len(
            recent_metrics
        )
        total_sources = sum(m.sources_processed for m in recent_metrics)
        total_successful = sum(m.successful for m in recent_metrics)
        avg_success_rate = total_successful / max(1, total_sources)
        avg_cache_hit_rate = sum(m.cache_hit_rate for m in recent_metrics) / len(
            recent_metrics
        )
        avg_load_balance = sum(m.load_balance_score for m in recent_metrics) / len(
            recent_metrics
        )

        return {
            "avg_response_time": avg_response_time,
            "avg_success_rate": avg_success_rate,
            "avg_cache_hit_rate": avg_cache_hit_rate,
            "avg_load_balance": avg_load_balance,
            "total_batches": len(recent_metrics),
            "total_sources": total_sources,
            "active_alerts": len(
                [
                    a
                    for a in self.alerts
                    if (datetime.now() - a["timestamp"]).seconds < 300
                ]
            ),
        }


class CrewAIHarvesterOptimized(CrewAIHarvesterIntelligence):
    """
    Phase 3: Optimization - Enhanced with load balancing, caching, and monitoring.
    """

    def __init__(self, project_root: Path):
        super().__init__(project_root)
        self.cache = AdaptiveCache(max_size=500)
        self.load_balancer = LoadBalancer()
        self.performance_monitor = PerformanceMonitor()

        # Register load balancing agents
        self._setup_load_balancing()

    def _setup_load_balancing(self):
        """Setup load balancing agents."""
        self.load_balancer.register_agent("content_fetcher", max_capacity=5)
        self.load_balancer.register_agent("content_analyzer", max_capacity=3)
        self.load_balancer.register_agent("quality_assessor", max_capacity=2)

    async def harvest_optimized(
        self, urls: List[str], batch_size: int = 5
    ) -> Dict[str, Any]:
        """Optimized harvest with load balancing and caching."""
        print("⚡ PHASE 3: OPTIMIZED HARVEST WITH LOAD BALANCING & CACHING")
        print("=" * 80)

        start_time = time.time()

        # Check cache first
        cached_results, uncached_urls = self._check_cache(urls)

        print(f"📦 Cache: {len(cached_results)} hits, {len(uncached_urls)} misses")
        print(f"📊 Cache hit rate: {self.cache.get_hit_rate():.2f}")

        # Harvest uncached sources with load balancing
        if uncached_urls:
            harvest_results = await self._harvest_with_load_balancing(
                uncached_urls, batch_size
            )
        else:
            harvest_results = []

        # Combine cached and fresh results
        all_results = self._combine_results(cached_results, harvest_results)

        # Process with intelligence
        if uncached_urls:
            intelligence_results = await self._process_with_intelligence(
                harvest_results
            )
        else:
            intelligence_results = {
                "content_analyses": [],
                "quality_assessments": [],
                "knowledge_synthesis": KnowledgeSynthesis([], [], [], [], [], 0.0),
            }

        # Update cache with new results
        if harvest_results:
            self._update_cache(harvest_results, intelligence_results)

        # Record performance metrics
        execution_time = time.time() - start_time
        metrics = self._create_performance_metrics(
            "optimized_batch", len(urls), len(all_results), execution_time
        )
        self.performance_monitor.record_metrics(metrics)

        # Return comprehensive results
        return {
            "cached_results": cached_results,
            "fresh_results": harvest_results,
            "all_results": all_results,
            "intelligence": intelligence_results,
            "cache_stats": self.cache.get_stats(),
            "load_balance_stats": self._get_load_balance_stats(),
            "performance_metrics": self.performance_monitor.get_performance_summary(),
            "optimization_stats": {
                "cache_hit_rate": self.cache.get_hit_rate(),
                "load_balance_score": self.load_balancer.get_load_balance_score(),
                "execution_time": execution_time,
                "sources_from_cache": len(cached_results),
                "sources_fetched": len(uncached_urls),
            },
        }

    def _check_cache(self, urls: List[str]) -> Tuple[List[Dict], List[str]]:
        """Check cache for URLs."""
        cached_results = []
        uncached_urls = []

        for url in urls:
            entry = self.cache.get(url)
            if entry:
                cached_results.append(
                    {
                        "url": url,
                        "content": entry.content,
                        "analysis": entry.analysis,
                        "from_cache": True,
                    }
                )
            else:
                uncached_urls.append(url)

        return cached_results, uncached_urls

    async def _harvest_with_load_balancing(
        self, urls: List[str], batch_size: int
    ) -> List[Dict]:
        """Harvest with load balancing."""
        # Create batches optimized for load balancing
        batches = self.create_batches(self.categorize_sources(urls), batch_size)

        # Process batches with concurrent limit based on agent availability
        semaphore = asyncio.Semaphore(3)  # Max concurrent batches
        tasks = []

        for batch in batches:
            task = self._process_batch_with_load_balancing(semaphore, batch)
            tasks.append(task)

        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Flatten results
        all_results = []
        for result in results:
            if isinstance(result, list):
                all_results.extend(result)
            elif isinstance(result, dict):
                all_results.append(result)

        return all_results

    async def _process_batch_with_load_balancing(
        self, semaphore: asyncio.Semaphore, batch
    ) -> List[Dict]:
        """Process batch with load balancing."""
        async with semaphore:
            batch_start = time.time()
            results = []

            for source in batch.sources:
                # Select agent based on source type
                agent_name = self.load_balancer.select_agent(source.source_type.value)
                source_start = time.time()

                try:
                    # Harvest source
                    harvest_result = await self._harvest_single_source(source)

                    # Update load balancer
                    response_time = time.time() - source_start
                    self.load_balancer.update_performance(
                        agent_name, response_time, harvest_result.success
                    )

                    if harvest_result.success:
                        results.append(
                            {
                                "url": source.url,
                                "content": harvest_result.data,
                                "agent": agent_name,
                                "response_time": response_time,
                                "from_cache": False,
                            }
                        )

                except Exception as e:
                    response_time = time.time() - source_start
                    self.load_balancer.update_performance(
                        agent_name, response_time, False
                    )
                    logging.error(f"Load balanced harvest failed: {e}")

            batch_time = time.time() - batch_start
            logging.info(
                f"Batch completed in {batch_time:.2f}s with {len(results)} results"
            )

            return results

    def _combine_results(self, cached: List[Dict], fresh: List[Dict]) -> List[Dict]:
        """Combine cached and fresh results."""
        return cached + fresh

    async def _process_with_intelligence(
        self, harvest_results: List[Dict]
    ) -> Dict[str, Any]:
        """Process fresh results with intelligence."""
        if not harvest_results:
            return {
                "content_analyses": [],
                "quality_assessments": [],
                "knowledge_synthesis": KnowledgeSynthesis([], [], [], [], [], 0.0),
            }

        # Extract contents for analysis
        contents = [
            result["content"] for result in harvest_results if result["content"]
        ]
        urls = [result["url"] for result in harvest_results]

        # AI Analysis
        analyses = []
        for content, url in zip(contents, urls):
            analysis = await self.analyze_content_ai(content, url)
            analyses.append(analysis)

        # Quality Assessment
        assessments = []
        for analysis, content in zip(analyses, contents):
            quality = await self.assess_quality(analysis, content)
            assessments.append(quality)

        # Knowledge Synthesis
        synthesis = await self.synthesize_knowledge(analyses)

        return {
            "content_analyses": analyses,
            "quality_assessments": assessments,
            "knowledge_synthesis": synthesis,
        }

    def _update_cache(self, harvest_results: List[Dict], intelligence_results: Dict):
        """Update cache with new results."""
        analyses = intelligence_results.get("content_analyses", [])

        for i, result in enumerate(harvest_results):
            if result["content"] and i < len(analyses):
                self.cache.put(
                    result["url"], result["content"], analyses[i], ttl=3600  # 1 hour
                )

    def _create_performance_metrics(
        self, batch_id: str, total_sources: int, successful: int, execution_time: float
    ) -> PerformanceMetrics:
        """Create performance metrics."""
        return PerformanceMetrics(
            timestamp=datetime.now(),
            batch_id=batch_id,
            sources_processed=total_sources,
            successful=successful,
            failed=total_sources - successful,
            execution_time=execution_time,
            memory_usage=0.5,  # Mock value
            cpu_usage=0.3,  # Mock value
            cache_hit_rate=self.cache.get_hit_rate(),
            load_balance_score=self.load_balancer.get_load_balance_score(),
        )

    def _get_load_balance_stats(self) -> Dict[str, Any]:
        """Get load balancing statistics."""
        return {
            "agents": {
                name: {
                    "current_load": metrics.current_load,
                    "max_capacity": metrics.max_capacity,
                    "avg_response_time": metrics.avg_response_time,
                    "success_rate": metrics.success_rate,
                }
                for name, metrics in self.load_balancer.agents.items()
            },
            "overall_balance_score": self.load_balancer.get_load_balance_score(),
        }


async def demo_phase3_optimization():
    """Demonstrate Phase 3 optimization capabilities."""
    print("⚡ CREWAI PARALLEL HARVESTER - PHASE 3: OPTIMIZATION DEMO")
    print("=" * 80)

    # Initialize
    project_root = Path(__file__).parent.parent
    harvester = CrewAIHarvesterOptimized(project_root)

    # Test sources (some duplicates to test caching)
    test_urls = [
        "https://docs.python.org/3/",
        "https://git1file.com/langchain-ai/langchain",
        "https://docs.crewai.com/",
        "https://docs.python.org/3/",  # Duplicate - should hit cache
        "https://git1file.com/openai/openai-python",
        "https://docs.crewai.com/",  # Duplicate - should hit cache
    ]

    print(
        f"📋 Testing Phase 3 with {len(test_urls)} sources (including duplicates for cache test)..."
    )

    # Run optimized harvest
    results = await harvester.harvest_optimized(test_urls)

    # Display results
    print(f"\n⚡ OPTIMIZATION RESULTS:")
    cache_stats = results["cache_stats"]
    load_stats = results["load_balance_stats"]
    perf_stats = results["performance_metrics"]
    opt_stats = results["optimization_stats"]

    print(f"   Cache Hit Rate: {opt_stats['cache_hit_rate']:.2f}")
    print(f"   Load Balance Score: {opt_stats['load_balance_score']:.2f}")
    print(f"   Execution Time: {opt_stats['execution_time']:.2f}s")
    print(f"   Sources from Cache: {opt_stats['sources_from_cache']}")
    print(f"   Sources Fetched: {opt_stats['sources_fetched']}")

    print(f"\n📊 CACHE STATS:")
    print(f"   Size: {cache_stats['size']}/{cache_stats['max_size']}")
    print(f"   Hits: {cache_stats['hits']}")
    print(f"   Misses: {cache_stats['misses']}")
    print(f"   Utilization: {cache_stats['utilization']:.2f}")

    print(f"\n⚖️  LOAD BALANCE STATS:")
    for agent, stats in load_stats["agents"].items():
        print(f"   {agent}: {stats['current_load']}/{stats['max_capacity']} load")

    print(f"\n📈 PERFORMANCE STATS:")
    if perf_stats:
        print(f"   Avg Response Time: {perf_stats.get('avg_response_time', 0):.2f}s")
        print(f"   Avg Success Rate: {perf_stats.get('avg_success_rate', 0):.2f}")
        print(f"   Active Alerts: {perf_stats.get('active_alerts', 0)}")

    print(f"\n✅ Phase 3 Optimization Demo Complete!")

    return harvester, results


if __name__ == "__main__":
    asyncio.run(demo_phase3_optimization())
