#!/usr/bin/env python3
"""🍷 Beta Feedback Collection for Master Sommelier

Collects and analyzes user feedback from Telegram beta testing.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Any, Optional

FEEDBACK_FILE = Path("feedback/beta_responses.jsonl")
ANALYSIS_FILE = Path("feedback/analysis_report.json")


def log_feedback(
    user_id: str, 
    query: str, 
    rating: int, 
    comment: str = "", 
    confidence: Optional[float] = None,
    command: str = "/research"
) -> Dict[str, Any]:
    """Log structured feedback from beta users"""
    FEEDBACK_FILE.parent.mkdir(exist_ok=True)
    
    entry = {
        "timestamp": datetime.now().isoformat(),
        "user_id": str(user_id),
        "query": query,
        "command": command,
        "rating": rating,  # 1-5
        "comment": comment,
        "confidence": confidence,
        "tags": []
    }
    
    # Auto-tag based on content
    if rating >= 4:
        entry["tags"].append("positive")
    elif rating <= 2:
        entry["tags"].append("needs_improvement")
    
    if "slow" in comment.lower() or "timeout" in comment.lower():
        entry["tags"].append("performance_issue")
    
    if "confident" in comment.lower() or "accuracy" in comment.lower():
        entry["tags"].append("confidence_concern")
    
    # Append to file
    with open(FEEDBACK_FILE, "a") as f:
        f.write(json.dumps(entry) + "\n")
    
    return entry


def analyze_feedback() -> Dict[str, Any]:
    """Analyze collected feedback and generate report"""
    if not FEEDBACK_FILE.exists():
        return {
            "status": "no_data",
            "message": "No feedback collected yet. Send beta invites!",
            "total_responses": 0
        }
    
    # Load all entries
    entries = []
    with open(FEEDBACK_FILE) as f:
        for line in f:
            if line.strip():
                try:
                    entries.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
    
    if not entries:
        return {"status": "empty", "message": "File exists but no valid entries"}
    
    # Calculate metrics
    ratings = [e["rating"] for e in entries]
    avg_rating = sum(ratings) / len(ratings)
    
    # Group by rating
    positive = len([r for r in ratings if r >= 4])
    neutral = len([r for r in ratings if r == 3])
    negative = len([r for r in ratings if r <= 2])
    
    # Most common queries
    from collections import Counter
    queries = [e["query"][:50] for e in entries]
    top_queries = Counter(queries).most_common(5)
    
    # Recent comments (last 3)
    recent_comments = [
        {"rating": e["rating"], "comment": e["comment"], "query": e["query"][:30]}
        for e in entries[-3:]
    ]
    
    # Generate actionable insights
    insights = []
    if avg_rating < 3.5:
        insights.append("🔴 CRITICAL: Average rating below 3.5 — immediate fixes needed")
    if avg_rating >= 4.0:
        insights.append("🟢 Strong positive reception — ready to expand beta")
    if negative > 0:
        low_rated = [e for e in entries if e["rating"] <= 2]
        insights.append(f"⚠️ {len(low_rated)} negative ratings — review comments for patterns")
    
    report = {
        "status": "success",
        "generated_at": datetime.now().isoformat(),
        "summary": {
            "total_responses": len(entries),
            "avg_rating": f"{avg_rating:.1f}/5",
            "positive_rate": f"{positive / len(entries):.0%}",
            "distribution": {
                "5_star": len([r for r in ratings if r == 5]),
                "4_star": len([r for r in ratings if r == 4]),
                "3_star": neutral,
                "2_star": len([r for r in ratings if r == 2]),
                "1_star": len([r for r in ratings if r == 1])
            }
        },
        "insights": insights,
        "top_queries": [f"{q} ({c}x)" for q, c in top_queries],
        "recent_feedback": recent_comments
    }
    
    # Save analysis
    with open(ANALYSIS_FILE, "w") as f:
        json.dump(report, f, indent=2)
    
    return report


def print_beta_dashboard():
    """Print formatted beta dashboard"""
    report = analyze_feedback()
    
    print("\n" + "="*60)
    print("🍷 MASTER SOMMELIER — BETA FEEDBACK DASHBOARD")
    print("="*60)
    
    if report["status"] != "success":
        print(f"\n📊 Status: {report['status']}")
        print(f"📝 {report['message']}")
        return
    
    summary = report["summary"]
    print(f"\n📊 TOTAL RESPONSES: {summary['total_responses']}")
    print(f"⭐ AVERAGE RATING: {summary['avg_rating']}")
    print(f"🟢 POSITIVE RATE: {summary['positive_rate']}")
    
    print("\n📈 RATING DISTRIBUTION:")
    dist = summary["distribution"]
    total = summary["total_responses"]
    for stars, count in dist.items():
        bar = "█" * count + "░" * (total - count)
        print(f"  {stars}: {bar} ({count})")
    
    print("\n💡 KEY INSIGHTS:")
    for insight in report["insights"]:
        print(f"  {insight}")
    
    print("\n🔝 TOP QUERIES:")
    for query in report["top_queries"]:
        print(f"  • {query}")
    
    print("\n💬 RECENT FEEDBACK:")
    for item in report["recent_feedback"]:
        stars = "⭐" * item["rating"]
        print(f"  [{stars}] {item['query']}...")
        if item["comment"]:
            print(f"      → {item['comment'][:60]}")
    
    print("\n" + "="*60)
    print("Generated:", report["generated_at"])
    print("="*60 + "\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "dashboard":
        print_beta_dashboard()
    else:
        # Test logging
        test_entry = log_feedback(
            user_id="test_user",
            query="Python async tutorial",
            rating=4,
            comment="Fast and helpful!",
            confidence=0.85
        )
        print("✅ Test feedback logged:", test_entry)
        print("\nRun: python scripts/collect_beta_feedback.py dashboard")
