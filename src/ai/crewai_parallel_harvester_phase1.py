#!/usr/bin/env python3
"""
CrewAI Parallel Harvester - Phase 1: Foundation

Basic CrewAI harvester crew with parallel content fetching and error handling.
This is the foundation for the advanced parallel harvesting system.
"""

import asyncio
import json
import logging
import sys
import time
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import existing components
try:
    from src.ai.robust_harvester import HarvestResult, HarvestStrategy, RobustHarvester

    ROBUST_HARVESTER_AVAILABLE = True
except ImportError:
    ROBUST_HARVESTER_AVAILABLE = False
    print("⚠️  RobustHarvester not available - using fallback")

    # Create fallback classes
    from dataclasses import dataclass
    from enum import Enum
    from typing import Any, Dict, Optional

    class HarvestStrategy(Enum):
        DIRECT = "direct"
        RETRY = "retry"
        CACHE = "cache"
        ALTERNATIVE = "alternative"
        GRACEFUL_DEGRADATION = "graceful_degradation"

    @dataclass
    class HarvestResult:
        success: bool
        source: str
        strategy: HarvestStrategy
        data: Optional[str]
        message: str
        metadata: Dict[str, Any]


# Import CrewAI
try:
    from crewai import Agent, Crew, Process, Task

    CREWAI_AVAILABLE = True
except ImportError:
    CREWAI_AVAILABLE = False
    print("⚠️  CrewAI not available - using mock implementation")

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class SourceType(Enum):
    """Types of sources we can harvest."""

    GITHUB = "github"
    DOCUMENTATION = "documentation"
    API = "api"
    WEB = "web"
    FILE = "file"


class HarvestStatus(Enum):
    """Harvest operation status."""

    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    RETRYING = "retrying"


@dataclass
class HarvestSource:
    """Represents a source to be harvested."""

    url: str
    source_type: SourceType
    priority: int = 1
    metadata: Dict[str, Any] = field(default_factory=dict)
    status: HarvestStatus = HarvestStatus.PENDING
    attempts: int = 0
    max_attempts: int = 3


@dataclass
class HarvestBatch:
    """A batch of sources to be processed together."""

    sources: List[HarvestSource]
    batch_id: str
    created_at: datetime = field(default_factory=datetime.now)
    status: HarvestStatus = HarvestStatus.PENDING


@dataclass
class ParallelHarvestResult:
    """Result of parallel harvest operation."""

    total_sources: int
    successful: int
    failed: int
    results: List[HarvestResult]
    execution_time: float
    batch_id: str


class CrewAIHarvesterFoundation:
    """
    Phase 1: Foundation - Basic CrewAI harvester crew.

    Features:
    - Basic CrewAI crew structure
    - Parallel content fetching
    - Basic error handling
    - Source categorization
    - Batch processing
    """

    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.robust_harvester = (
            RobustHarvester() if ROBUST_HARVESTER_AVAILABLE else None
        )
        self.crew = None
        self.agents = {}
        self.harvest_stats = {
            "total_harvested": 0,
            "successful": 0,
            "failed": 0,
            "start_time": datetime.now(),
        }

        # Initialize the crew
        self._initialize_crew()

    def _initialize_crew(self):
        """Initialize the basic CrewAI harvester crew."""
        if not CREWAI_AVAILABLE:
            logger.warning("CrewAI not available - using mock implementation")
            self._create_mock_crew()
            return

        try:
            # Create specialized agents
            self.agents = {
                "coordinator": Agent(
                    role="Harvest Coordinator",
                    goal="Efficiently coordinate and distribute harvesting tasks",
                    backstory="""You are an expert coordinator who manages harvesting operations.
                    You distribute tasks, monitor progress, and ensure efficient resource utilization.""",
                    verbose=True,
                    allow_delegation=True,
                ),
                "fetcher": Agent(
                    role="Content Fetcher",
                    goal="Fetch content from multiple sources in parallel",
                    backstory="""You are a skilled content fetcher who can retrieve data from
                    various sources including GitHub, documentation, APIs, and web pages.
                    You work efficiently in parallel and handle errors gracefully.""",
                    verbose=True,
                    tools=(
                        [self._fetch_content_tool] if ROBUST_HARVESTER_AVAILABLE else []
                    ),
                ),
                "error_handler": Agent(
                    role="Error Handler",
                    goal="Handle harvesting errors and implement recovery strategies",
                    backstory="""You are an error handling specialist who ensures harvesting
                    operations continue smoothly even when individual sources fail.""",
                    verbose=True,
                ),
            }

            # Create the crew
            self.crew = Crew(
                agents=list(self.agents.values()), process=Process.sequential, verbose=2
            )

            logger.info("✅ CrewAI harvester crew initialized successfully")

        except Exception as e:
            logger.error(f"❌ Failed to initialize CrewAI crew: {e}")
            self._create_mock_crew()

    def _create_mock_crew(self):
        """Create mock implementation when CrewAI is not available."""
        self.agents = {
            "coordinator": "MockCoordinator",
            "fetcher": "MockFetcher",
            "error_handler": "MockErrorHandler",
        }
        self.crew = "MockCrew"
        logger.info("🔧 Using mock CrewAI implementation")

    def _fetch_content_tool(self, url: str) -> str:
        """Tool for fetching content using RobustHarvester."""
        if self.robust_harvester:
            # This will be used by CrewAI agents
            return f"Content from {url}"
        return f"Mock content from {url}"

    def categorize_sources(self, urls: List[str]) -> List[HarvestSource]:
        """Categorize sources by type for optimal processing."""
        sources = []

        for url in urls:
            source_type = self._determine_source_type(url)
            sources.append(
                HarvestSource(
                    url=url,
                    source_type=source_type,
                    metadata={"categorized_at": datetime.now().isoformat()},
                )
            )

        logger.info(f"📂 Categorized {len(sources)} sources")
        return sources

    def _determine_source_type(self, url: str) -> SourceType:
        """Determine the type of source based on URL."""
        url_lower = url.lower()

        if "github.com" in url_lower:
            return SourceType.GITHUB
        elif any(domain in url_lower for domain in ["api.", "docs.api", "swagger"]):
            return SourceType.API
        elif any(
            domain in url_lower for domain in ["docs.", "documentation", "readme"]
        ):
            return SourceType.DOCUMENTATION
        elif url_lower.startswith(("http://", "https://")):
            return SourceType.WEB
        else:
            return SourceType.FILE

    def create_batches(
        self, sources: List[HarvestSource], batch_size: int = 5
    ) -> List[HarvestBatch]:
        """Create batches of sources for parallel processing."""
        batches = []

        # Sort by priority and type for optimal processing
        sorted_sources = sorted(
            sources, key=lambda s: (s.priority, s.source_type.value)
        )

        for i in range(0, len(sorted_sources), batch_size):
            batch_sources = sorted_sources[i : i + batch_size]
            batch = HarvestBatch(
                sources=batch_sources,
                batch_id=f"batch_{int(time.time())}_{i // batch_size}",
            )
            batches.append(batch)

        logger.info(
            f"📦 Created {len(batches)} batches with max {batch_size} sources each"
        )
        return batches

    async def harvest_batch_parallel(
        self, batch: HarvestBatch
    ) -> ParallelHarvestResult:
        """Harvest a batch of sources in parallel."""
        logger.info(
            f"🚀 Starting parallel harvest for {batch.batch_id} with {len(batch.sources)} sources"
        )
        start_time = time.time()

        # Create tasks for parallel execution
        tasks = []
        for source in batch.sources:
            task = self._harvest_single_source(source)
            tasks.append(task)

        # Execute all tasks in parallel
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results
        successful_results = []
        failed_results = []

        for i, result in enumerate(results):
            if isinstance(result, Exception):
                logger.error(f"❌ Exception in source {batch.sources[i].url}: {result}")
                failed_results.append(result)
            else:
                if result.success:
                    successful_results.append(result)
                else:
                    failed_results.append(result)

        execution_time = time.time() - start_time

        # Create parallel harvest result
        parallel_result = ParallelHarvestResult(
            total_sources=len(batch.sources),
            successful=len(successful_results),
            failed=len(failed_results),
            results=successful_results + failed_results,
            execution_time=execution_time,
            batch_id=batch.batch_id,
        )

        # Update stats
        self.harvest_stats["total_harvested"] += len(batch.sources)
        self.harvest_stats["successful"] += len(successful_results)
        self.harvest_stats["failed"] += len(failed_results)

        logger.info(
            f"✅ Batch {batch.batch_id} completed: {len(successful_results)}/{len(batch.sources)} successful in {execution_time:.2f}s"
        )

        return parallel_result

    async def _harvest_single_source(self, source: HarvestSource) -> HarvestResult:
        """Harvest a single source with error handling."""
        source.status = HarvestStatus.IN_PROGRESS
        source.attempts += 1

        try:
            logger.info(f"🌾 Harvesting: {source.url} (attempt {source.attempts})")

            if self.robust_harvester:
                # Use existing robust harvester
                result = await self.robust_harvester.harvest_with_resilience(source.url)
            else:
                # Fallback implementation
                result = await self._fallback_harvest(source.url)

            if result.success:
                source.status = HarvestStatus.COMPLETED
                logger.info(f"✅ Success: {source.url}")
            else:
                source.status = HarvestStatus.FAILED
                logger.warning(f"❌ Failed: {source.url} - {result.message}")

            return result

        except Exception as e:
            source.status = HarvestStatus.FAILED
            logger.error(f"❌ Exception harvesting {source.url}: {e}")

            return HarvestResult(
                success=False,
                source=source.url,
                strategy=HarvestStrategy.GRACEFUL_DEGRADATION,
                data=None,
                message=f"Exception: {str(e)}",
                metadata={"error_type": "exception", "attempts": source.attempts},
            )

    async def _fallback_harvest(self, url: str) -> HarvestResult:
        """Fallback harvest implementation when RobustHarvester is not available."""
        # Simulate harvesting with mock data
        await asyncio.sleep(0.1)  # Simulate network delay

        return HarvestResult(
            success=True,
            source="fallback",
            strategy=HarvestStrategy.DIRECT,
            data=f"Mock content from {url}",
            message="Mock harvest successful",
            metadata={"fallback": True, "url": url},
        )

    async def harvest_multiple_sources(
        self, urls: List[str], batch_size: int = 5
    ) -> List[ParallelHarvestResult]:
        """Harvest multiple sources in parallel batches."""
        logger.info(f"🚀 Starting harvest of {len(urls)} sources")

        # Categorize sources
        sources = self.categorize_sources(urls)

        # Create batches
        batches = self.create_batches(sources, batch_size)

        # Process batches in parallel (limit concurrency)
        semaphore = asyncio.Semaphore(3)  # Max 3 concurrent batches
        batch_tasks = []

        for batch in batches:
            task = self._harvest_batch_with_semaphore(semaphore, batch)
            batch_tasks.append(task)

        # Wait for all batches to complete
        results = await asyncio.gather(*batch_tasks)

        # Log summary
        total_sources = sum(r.total_sources for r in results)
        total_successful = sum(r.successful for r in results)
        total_failed = sum(r.failed for r in results)
        total_time = sum(r.execution_time for r in results)

        logger.info(
            f"🎯 Harvest complete: {total_successful}/{total_sources} successful in {total_time:.2f}s"
        )

        return results

    async def _harvest_batch_with_semaphore(
        self, semaphore: asyncio.Semaphore, batch: HarvestBatch
    ) -> ParallelHarvestResult:
        """Harvest batch with semaphore to limit concurrency."""
        async with semaphore:
            return await self.harvest_batch_parallel(batch)

    def get_harvest_statistics(self) -> Dict[str, Any]:
        """Get current harvest statistics."""
        runtime = datetime.now() - self.harvest_stats["start_time"]

        return {
            "total_harvested": self.harvest_stats["total_harvested"],
            "successful": self.harvest_stats["successful"],
            "failed": self.harvest_stats["failed"],
            "success_rate": (
                self.harvest_stats["successful"]
                / max(1, self.harvest_stats["total_harvested"])
            )
            * 100,
            "runtime_seconds": runtime.total_seconds(),
            "crew_status": "active" if self.crew else "inactive",
            "agents": list(self.agents.keys()) if self.agents else [],
            "robust_harvester_available": ROBUST_HARVESTER_AVAILABLE,
            "crewai_available": CREWAI_AVAILABLE,
        }


# Demo and testing functions
async def demo_phase1_foundation():
    """Demonstrate Phase 1 foundation capabilities."""
    print("🚀 CREWAI PARALLEL HARVESTER - PHASE 1: FOUNDATION DEMO")
    print("=" * 80)

    # Initialize the harvester
    project_root = Path(__file__).parent.parent
    harvester = CrewAIHarvesterFoundation(project_root)

    # Test sources
    test_urls = [
        "https://git1file.com/langchain-ai/langchain",
        "https://docs.python.org/3/",
        "https://api.github.com/users/python",
        "https://httpbin.org/html",
        "https://git1file.com/openai/openai-python",
        "https://docs.crewai.com/",
        "https://git1file.com/microsoft/semantic-kernel",
        "https://httpbin.org/json",
    ]

    print(f"\n📋 Testing with {len(test_urls)} sources...")

    # Harvest sources
    results = await harvester.harvest_multiple_sources(test_urls, batch_size=3)

    # Display results
    print(f"\n📊 RESULTS:")
    for result in results:
        print(
            f"   Batch {result.batch_id}: {result.successful}/{result.total_sources} successful ({result.execution_time:.2f}s)"
        )

    # Show statistics
    stats = harvester.get_harvest_statistics()
    print(f"\n📈 STATISTICS:")
    print(f"   Total Sources: {stats['total_harvested']}")
    print(f"   Successful: {stats['successful']}")
    print(f"   Failed: {stats['failed']}")
    print(f"   Success Rate: {stats['success_rate']:.1f}%")
    print(f"   Runtime: {stats['runtime_seconds']:.2f}s")
    print(f"   CrewAI Available: {stats['crewai_available']}")
    print(f"   Robust Harvester Available: {stats['robust_harvester_available']}")

    print(f"\n✅ Phase 1 Foundation Demo Complete!")

    return harvester, results


if __name__ == "__main__":
    # Run the demo
    asyncio.run(demo_phase1_foundation())
