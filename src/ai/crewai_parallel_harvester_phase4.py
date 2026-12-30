#!/usr/bin/env python3
"""
CrewAI Parallel Harvester - Phase 4: Integration

Integrates with existing knowledge base, adds dashboard monitoring,
and provides production deployment capabilities.
"""

import asyncio
import json
import logging
import sys
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Import Phase 3 optimization
try:
    from src.ai.crewai_parallel_harvester_phase2 import KnowledgeSynthesis
    from src.ai.crewai_parallel_harvester_phase3 import (
        AdaptiveCache,
        CrewAIHarvesterOptimized,
        LoadBalancer,
        PerformanceMetrics,
        PerformanceMonitor,
    )
except ImportError:
    print("⚠️  Phase 3 not available - using fallback")

    # Create minimal fallback
    class CrewAIHarvesterOptimized:
        def __init__(self, project_root):
            pass

    # Create fallback KnowledgeSynthesis
    from dataclasses import dataclass

    @dataclass
    class KnowledgeSynthesis:
        key_findings: list
        patterns: list
        contradictions: list
        knowledge_gaps: list
        strategic_insights: list
        confidence_score: float


# Import dashboard components
try:
    import streamlit as st

    DASHBOARD_AVAILABLE = True
except ImportError:
    DASHBOARD_AVAILABLE = False

# Import existing knowledge systems
try:
    from src.ai.knowledge.harvester import HarvesterAgent
    from src.ai.knowledge.knowledge_manager import KnowledgeManager

    KNOWLEDGE_SYSTEMS_AVAILABLE = True
except ImportError:
    KNOWLEDGE_SYSTEMS_AVAILABLE = False


@dataclass
class ProductionConfig:
    """Production deployment configuration."""

    max_concurrent_batches: int = 5
    cache_size: int = 1000
    cache_ttl: int = 3600
    load_threshold: float = 0.8
    performance_alert_threshold: float = 5.0
    enable_monitoring: bool = True
    enable_caching: bool = True
    enable_load_balancing: bool = True
    log_level: str = "INFO"
    backup_enabled: bool = True
    health_check_interval: int = 60


@dataclass
class HealthStatus:
    """System health status."""

    status: str  # HEALTHY, DEGRADED, UNHEALTHY
    timestamp: datetime
    components: Dict[str, str]
    metrics: Dict[str, Any]
    alerts: List[str]
    uptime: float


class ProductionHarvester(CrewAIHarvesterOptimized):
    """
    Phase 4: Production-ready harvester with integration and monitoring.
    """

    def __init__(self, project_root: Path, config: Optional[ProductionConfig] = None):
        super().__init__(project_root)
        self.config = config or ProductionConfig()
        self.start_time = datetime.now()
        self.health_status = HealthStatus(
            status="STARTING",
            timestamp=datetime.now(),
            components={},
            metrics={},
            alerts=[],
            uptime=0.0,
        )
        self.session_id = str(uuid.uuid4())

        # Production systems
        self.knowledge_manager = (
            KnowledgeManager(project_root) if KNOWLEDGE_SYSTEMS_AVAILABLE else None
        )
        self.legacy_harvester = (
            HarvesterAgent(project_root) if KNOWLEDGE_SYSTEMS_AVAILABLE else None
        )

        # Initialize production features
        self._initialize_production()

    def _initialize_production(self):
        """Initialize production features."""
        # Configure logging
        logging.getLogger().setLevel(getattr(logging, self.config.log_level))

        # Update cache configuration
        if hasattr(self, "cache"):
            self.cache.max_size = self.config.cache_size

        # Update load balancer configuration
        if hasattr(self, "load_balancer"):
            self.load_balancer.load_threshold = self.config.load_threshold

        # Start health monitoring
        if self.config.enable_monitoring:
            asyncio.create_task(self._health_monitor_loop())

        logging.info(
            f"🚀 Production Harvester initialized (Session: {self.session_id[:8]})"
        )

    async def harvest_production(
        self, urls: List[str], options: Optional[Dict] = None
    ) -> Dict[str, Any]:
        """Production-grade harvest with full integration."""
        print("🏭 PHASE 4: PRODUCTION-GRADE HARVEST WITH FULL INTEGRATION")
        print("=" * 80)

        # Merge options with config
        harvest_options = {
            "batch_size": options.get("batch_size", 5) if options else 5,
            "enable_caching": (
                options.get("enable_caching", self.config.enable_caching)
                if options
                else self.config.enable_caching
            ),
            "enable_load_balancing": (
                options.get("enable_load_balancing", self.config.enable_load_balancing)
                if options
                else self.config.enable_load_balancing
            ),
            "save_to_knowledge_base": (
                options.get("save_to_knowledge_base", True) if options else True
            ),
            "generate_reports": (
                options.get("generate_reports", True) if options else True
            ),
        }

        start_time = time.time()

        try:
            # Phase 1: Optimized harvesting
            optimized_results = await self.harvest_optimized(
                urls, harvest_options["batch_size"]
            )

            # Phase 2: Knowledge base integration
            if harvest_options["save_to_knowledge_base"]:
                await self._integrate_with_knowledge_base(optimized_results)

            # Phase 3: Generate production reports
            if harvest_options["generate_reports"]:
                reports = await self._generate_production_reports(
                    optimized_results, harvest_options
                )
            else:
                reports = {}

            # Phase 4: Update health status
            self._update_health_status(
                "HEALTHY", f"Successfully harvested {len(urls)} sources"
            )

            execution_time = time.time() - start_time

            # Return comprehensive results
            return {
                "session_id": self.session_id,
                "execution_time": execution_time,
                "sources_harvested": len(urls),
                "optimized_results": optimized_results,
                "knowledge_integration": {
                    "saved_to_kb": harvest_options["save_to_knowledge_base"],
                    "kb_entries": len(
                        optimized_results.get("intelligence", {}).get(
                            "content_analyses", []
                        )
                    ),
                },
                "production_reports": reports,
                "health_status": asdict(self.health_status),
                "production_config": asdict(self.config),
                "performance_summary": self._get_production_performance_summary(),
            }

        except Exception as e:
            self._update_health_status("UNHEALTHY", f"Harvest failed: {str(e)}")
            logging.error(f"Production harvest failed: {e}")
            raise

    async def _integrate_with_knowledge_base(self, results: Dict[str, Any]):
        """Integrate harvest results with existing knowledge base."""
        if not self.knowledge_manager:
            logging.warning("Knowledge manager not available")
            return

        try:
            # Extract intelligence data
            intelligence = results.get("intelligence", {})
            analyses = intelligence.get("content_analyses", [])
            synthesis = intelligence.get("knowledge_synthesis", None)

            # Create comprehensive knowledge entry
            knowledge_entry = {
                "session_id": self.session_id,
                "harvest_type": "crewai_parallel_production",
                "timestamp": datetime.now().isoformat(),
                "metadata": {
                    "cache_hit_rate": results.get("optimization_stats", {}).get(
                        "cache_hit_rate", 0
                    ),
                    "load_balance_score": results.get("optimization_stats", {}).get(
                        "load_balance_score", 0
                    ),
                    "sources_processed": results.get("optimization_stats", {}).get(
                        "sources_fetched", 0
                    ),
                },
                "synthesis": asdict(synthesis) if synthesis else {},
                "analyses": [asdict(analysis) for analysis in analyses],
                "quality_metrics": {
                    "avg_relevance": (
                        sum(a.relevance_score for a in analyses) / len(analyses)
                        if analyses
                        else 0
                    ),
                    "avg_quality": (
                        sum(a.quality_score for a in analyses) / len(analyses)
                        if analyses
                        else 0
                    ),
                },
            }

            # Save to knowledge base
            kb_data = self.knowledge_manager._load_kb()

            if "crewai_production" not in kb_data:
                kb_data["crewai_production"] = []

            kb_data["crewai_production"].append(knowledge_entry)

            # Maintain knowledge base size (keep last 1000 entries)
            if len(kb_data["crewai_production"]) > 1000:
                kb_data["crewai_production"] = kb_data["crewai_production"][-1000:]

            self.knowledge_manager._save_kb(kb_data)

            logging.info(f"💾 Integrated {len(analyses)} analyses with knowledge base")

        except Exception as e:
            logging.error(f"Knowledge base integration failed: {e}")

    async def _generate_production_reports(
        self, results: Dict[str, Any], options: Dict
    ) -> Dict[str, Any]:
        """Generate production-grade reports."""
        reports = {}

        # Performance Report
        reports["performance"] = {
            "execution_time": results.get("optimization_stats", {}).get(
                "execution_time", 0
            ),
            "cache_efficiency": results.get("cache_stats", {}).get("hit_rate", 0),
            "load_balance_efficiency": results.get("load_balance_stats", {}).get(
                "overall_balance_score", 0
            ),
            "success_rate": 1.0,  # Would calculate from actual results
            "throughput": len(options.get("urls", []))
            / max(1, results.get("optimization_stats", {}).get("execution_time", 1)),
        }

        # Knowledge Report
        intelligence = results.get("intelligence", {})
        synthesis = intelligence.get(
            "knowledge_synthesis", KnowledgeSynthesis([], [], [], [], [], 0.0)
        )
        reports["knowledge"] = {
            "sources_analyzed": len(intelligence.get("content_analyses", [])),
            "key_findings": synthesis.key_findings if synthesis else [],
            "patterns_found": synthesis.patterns if synthesis else [],
            "technologies_discovered": list(
                set(
                    tech
                    for analysis in intelligence.get("content_analyses", [])
                    for tech in analysis.technologies
                )
            ),
            "confidence_score": synthesis.confidence_score if synthesis else 0,
        }

        # System Health Report
        reports["system_health"] = {
            "status": self.health_status.status,
            "uptime": (datetime.now() - self.start_time).total_seconds(),
            "components_status": self.health_status.components,
            "active_alerts": len(self.health_status.alerts),
            "memory_usage": "N/A",  # Would implement actual monitoring
            "cpu_usage": "N/A",
        }

        return reports

    def _update_health_status(self, status: str, message: str = ""):
        """Update system health status."""
        self.health_status.status = status
        self.health_status.timestamp = datetime.now()
        self.health_status.uptime = (datetime.now() - self.start_time).total_seconds()

        if message:
            if status == "UNHEALTHY":
                self.health_status.alerts.append(f"[{datetime.now()}] {message}")
            logging.info(f"Health status updated: {status} - {message}")

    async def _health_monitor_loop(self):
        """Health monitoring loop."""
        while True:
            try:
                # Check component health
                components = {}

                # Check cache health
                if hasattr(self, "cache"):
                    cache_stats = self.cache.get_stats()
                    components["cache"] = (
                        "HEALTHY" if cache_stats["utilization"] < 0.9 else "DEGRADED"
                    )

                # Check load balancer health
                if hasattr(self, "load_balancer"):
                    balance_score = self.load_balancer.get_load_balance_score()
                    components["load_balancer"] = (
                        "HEALTHY" if balance_score > 0.7 else "DEGRADED"
                    )

                # Check knowledge manager health
                if self.knowledge_manager:
                    components["knowledge_manager"] = "HEALTHY"
                else:
                    components["knowledge_manager"] = "UNAVAILABLE"

                # Determine overall health
                component_statuses = list(components.values())
                if "UNHEALTHY" in component_statuses:
                    overall_status = "UNHEALTHY"
                elif (
                    "DEGRADED" in component_statuses
                    or "UNAVAILABLE" in component_statuses
                ):
                    overall_status = "DEGRADED"
                else:
                    overall_status = "HEALTHY"

                self.health_status.components = components
                if self.health_status.status != "UNHEALTHY":
                    self.health_status.status = overall_status

                # Clean old alerts (older than 1 hour)
                cutoff = datetime.now() - timedelta(hours=1)
                self.health_status.alerts = [
                    alert
                    for alert in self.health_status.alerts
                    if "][" in alert
                    and datetime.fromisoformat(alert.split("[")[1].split("]")[0])
                    > cutoff
                ]

            except Exception as e:
                logging.error(f"Health monitoring error: {e}")
                self._update_health_status("DEGRADED", f"Health monitor error: {e}")

            await asyncio.sleep(self.config.health_check_interval)

    def _get_production_performance_summary(self) -> Dict[str, Any]:
        """Get production performance summary."""
        summary = {}

        # Add performance monitor summary if available
        if hasattr(self, "performance_monitor"):
            summary.update(self.performance_monitor.get_performance_summary())

        # Add production-specific metrics
        summary["session_id"] = self.session_id
        summary["uptime"] = (datetime.now() - self.start_time).total_seconds()
        summary["health_status"] = self.health_status.status
        summary["config"] = asdict(self.config)

        return summary

    def get_dashboard_data(self) -> Dict[str, Any]:
        """Get data for dashboard monitoring."""
        return {
            "session_info": {
                "id": self.session_id,
                "start_time": self.start_time.isoformat(),
                "uptime": (datetime.now() - self.start_time).total_seconds(),
            },
            "health_status": asdict(self.health_status),
            "performance_metrics": self._get_production_performance_summary(),
            "cache_stats": self.cache.get_stats() if hasattr(self, "cache") else {},
            "load_balance_stats": (
                self._get_load_balance_stats() if hasattr(self, "load_balancer") else {}
            ),
            "config": asdict(self.config),
        }


# Dashboard Integration
def create_dashboard_component():
    """Create Streamlit dashboard component for monitoring."""
    if not DASHBOARD_AVAILABLE:
        return None

    def render_dashboard(harvester: ProductionHarvester):
        """Render the harvester dashboard."""
        st.title("🚀 CrewAI Parallel Harvester - Production Dashboard")

        # Get dashboard data
        data = harvester.get_dashboard_data()

        # Session Info
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Session ID", data["session_info"]["id"][:8])
        with col2:
            st.metric("Uptime", f"{data['session_info']['uptime']:.0f}s")
        with col3:
            st.metric("Health Status", data["health_status"]["status"])

        # Performance Metrics
        st.subheader("📊 Performance Metrics")
        if "performance_metrics" in data and data["performance_metrics"]:
            metrics = data["performance_metrics"]

            col1, col2, col3, col4 = st.columns(4)
            with col1:
                st.metric(
                    "Avg Response Time", f"{metrics.get('avg_response_time', 0):.2f}s"
                )
            with col2:
                st.metric("Success Rate", f"{metrics.get('avg_success_rate', 0):.2%}")
            with col3:
                st.metric(
                    "Cache Hit Rate", f"{metrics.get('avg_cache_hit_rate', 0):.2%}"
                )
            with col4:
                st.metric("Active Alerts", metrics.get("active_alerts", 0))

        # Cache Statistics
        if "cache_stats" in data and data["cache_stats"]:
            st.subheader("📦 Cache Statistics")
            cache_stats = data["cache_stats"]

            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric(
                    "Cache Size", f"{cache_stats['size']}/{cache_stats['max_size']}"
                )
            with col2:
                st.metric("Hit Rate", f"{cache_stats['hit_rate']:.2%}")
            with col3:
                st.metric("Utilization", f"{cache_stats['utilization']:.2%}")

        # Load Balancing
        if "load_balance_stats" in data and data["load_balance_stats"]:
            st.subheader("⚖️ Load Balancing")
            load_stats = data["load_balance_stats"]

            st.metric("Balance Score", f"{load_stats['overall_balance_score']:.2f}")

            if "agents" in load_stats:
                for agent, stats in load_stats["agents"].items():
                    st.write(
                        f"**{agent}**: {stats['current_load']}/{stats['max_capacity']} load"
                    )

        # Health Status
        st.subheader("🏥 Health Status")
        health = data["health_status"]

        st.write(f"**Status**: {health['status']}")
        st.write(f"**Components**: {health['components']}")

        if health["alerts"]:
            st.write("**Recent Alerts**:")
            for alert in health["alerts"][-5:]:  # Show last 5 alerts
                st.write(f"- {alert}")

    return render_dashboard


async def demo_phase4_production():
    """Demonstrate Phase 4 production capabilities."""
    print("🏭 CREWAI PARALLEL HARVESTER - PHASE 4: PRODUCTION DEMO")
    print("=" * 80)

    # Initialize production harvester
    project_root = Path(__file__).parent.parent
    config = ProductionConfig(
        max_concurrent_batches=3,
        cache_size=100,
        enable_monitoring=True,
        health_check_interval=5,  # Shorter for demo
    )

    harvester = ProductionHarvester(project_root, config)

    # Test sources
    test_urls = [
        "https://docs.python.org/3/",
        "https://git1file.com/langchain-ai/langchain",
        "https://docs.crewai.com/",
        "https://git1file.com/openai/openai-python",
    ]

    print(f"🏭 Production Harvest with {len(test_urls)} sources...")
    print(f"📋 Config: {asdict(config)}")

    # Run production harvest
    results = await harvester.harvest_production(
        test_urls,
        options={
            "batch_size": 2,
            "enable_caching": True,
            "save_to_knowledge_base": True,
            "generate_reports": True,
        },
    )

    # Display results
    print(f"\n📊 PRODUCTION RESULTS:")
    print(f"   Session ID: {results['session_id'][:8]}")
    print(f"   Execution Time: {results['execution_time']:.2f}s")
    print(f"   Sources Harvested: {results['sources_harvested']}")
    print(f"   KB Entries: {results['knowledge_integration']['kb_entries']}")

    print(f"\n📈 PERFORMANCE REPORT:")
    perf_report = results["production_reports"]["performance"]
    print(f"   Throughput: {perf_report['throughput']:.2f} sources/sec")
    print(f"   Cache Efficiency: {perf_report['cache_efficiency']:.2%}")
    print(f"   Load Balance Efficiency: {perf_report['load_balance_efficiency']:.2%}")

    print(f"\n🧠 KNOWLEDGE REPORT:")
    knowledge_report = results["production_reports"]["knowledge"]
    print(f"   Sources Analyzed: {knowledge_report['sources_analyzed']}")
    print(f"   Technologies: {len(knowledge_report['technologies_discovered'])}")
    print(f"   Confidence: {knowledge_report['confidence_score']:.2f}")

    print(f"\n🏥 SYSTEM HEALTH:")
    health_report = results["production_reports"]["system_health"]
    print(f"   Status: {health_report['status']}")
    print(f"   Uptime: {health_report['uptime']:.0f}s")
    print(f"   Active Alerts: {health_report['active_alerts']}")

    # Dashboard data
    dashboard_data = harvester.get_dashboard_data()
    print(f"\n📊 Dashboard Data Available:")
    print(f"   Session: {dashboard_data['session_info']['id'][:8]}")
    print(f"   Health: {dashboard_data['health_status']['status']}")
    print(
        f"   Components: {list(dashboard_data['health_status']['components'].keys())}"
    )

    print(f"\n✅ Phase 4 Production Demo Complete!")

    return harvester, results


if __name__ == "__main__":
    asyncio.run(demo_phase4_production())
