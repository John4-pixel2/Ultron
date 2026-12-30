#!/usr/bin/env python3
"""
Show Supabase Memory — visualize agent_activities learning data.

Run:  python scripts/show_memory.py [agent_name]

Shows:
  - Success/failure rates per agent
  - Model performance comparison
  - Recent failures with error messages
  - Analyzer recommendations
"""
import os
import sys
from pathlib import Path
from datetime import datetime
from collections import Counter

sys.path.insert(0, str(Path(__file__).parent.parent.resolve()))

from dotenv import load_dotenv
load_dotenv(Path(__file__).parent.parent / ".env")


def extract_status(record):
    meta = record.get("metadata", {})
    if isinstance(meta, dict) and "status" in meta:
        return meta.get("status", "unknown")
    return record.get("status", "unknown")


def extract_meta(record, key, default=""):
    meta = record.get("metadata", {})
    if isinstance(meta, dict):
        return meta.get(key, default)
    return default


def main():
    from src.ai.reflective_analyzer_agent import ReflectiveAnalyzerAgent

    agent_filter = sys.argv[1] if len(sys.argv) > 1 else None

    analyzer = ReflectiveAnalyzerAgent()
    if not analyzer.is_available():
        print("❌ Analyzer not connected — check SUPABASE_URL/KEY in .env")
        sys.exit(1)

    activities = analyzer._query_activities(agent_filter, 200)

    print("=" * 60)
    print("  SUPABASE MEMORY — Agent Learning Data")
    print("=" * 60)
    if agent_filter:
        print(f"  Filter: {agent_filter}")
    print()

    # Summary
    successes = [r for r in activities if extract_status(r) == "success"]
    failures = [r for r in activities if extract_status(r) not in ("success", "unknown")]
    unknown = [r for r in activities if extract_status(r) == "unknown"]

    print(f"  Total activities:  {len(activities)}")
    print(f"  Successes:          {len(successes)}")
    print(f"  Failures:           {len(failures)}")
    print(f"  Unknown (legacy):   {len(unknown)}")
    print()

    # Per-agent stats
    print("-" * 60)
    print("  AGENT STATISTICS")
    print("-" * 60)
    agent_stats = {}
    for r in activities:
        agent = r.get("agent_type", "?")
        status = extract_status(r)
        if agent not in agent_stats:
            agent_stats[agent] = Counter()
        agent_stats[agent][status] += 1

    for agent, stats in sorted(agent_stats.items(), key=lambda x: -sum(x[1].values())):
        total = sum(stats.values())
        succ = stats.get("success", 0)
        fail = stats.get("failed", 0) + stats.get("failure", 0)
        print(f"  {agent:25s} total={total:3d}  success={succ:3d}  failed={fail:3d}")
    print()

    # Model performance
    print("-" * 60)
    print("  MODEL PERFORMANCE")
    print("-" * 60)
    model_stats = {}
    for r in activities:
        model = extract_meta(r, "model", "unknown") or "unknown"
        status = extract_status(r)
        if model not in model_stats:
            model_stats[model] = Counter()
        model_stats[model][status] += 1

    for model, stats in sorted(model_stats.items(), key=lambda x: -sum(x[1].values())):
        total = sum(stats.values())
        succ = stats.get("success", 0)
        rate = succ / total * 100 if total > 0 else 0
        print(f"  {model:30s} total={total:3d}  success_rate={rate:5.1f}%")
    print()

    # Recent failures
    print("-" * 60)
    print("  RECENT FAILURES")
    print("-" * 60)
    if not failures:
        print("  (none — all recent activities succeeded)")
    else:
        for r in failures[:5]:
            agent = r.get("agent_type", "?")
            error = extract_meta(r, "error_message", "") or extract_meta(r, "error", "")
            model = extract_meta(r, "model", "?")
            ts = r.get("created_at", "")[:19]
            print(f"  [{ts}] {agent}")
            if model != "unknown":
                print(f"    model: {model}")
            if error:
                print(f"    error: {error[:100]}")
            print()
    print()

    # Recommendations
    print("-" * 60)
    print("  ANALYZER RECOMMENDATIONS")
    print("-" * 60)
    recs = analyzer.get_recommendations(agent_filter)
    for r in recs:
        print(f"  {r}")
    print()

    # System health
    print("-" * 60)
    print("  SYSTEM HEALTH")
    print("-" * 60)
    health = analyzer.get_system_health()
    print(f"  Available:         {health.get('available')}")
    print(f"  Success rate:      {health.get('success_rate', 0):.1%}")
    print(f"  Simulation count:  {health.get('simulation_mode_count', 0)}")
    print(f"  Agents seen:       {', '.join(health.get('agents_seen', []))}")
    print("=" * 60)


if __name__ == "__main__":
    main()
