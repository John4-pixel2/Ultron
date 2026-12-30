"""
Seed Supabase with test data for ReflectiveAnalyzerAgent pattern learning.

This script creates sample agent_activities records to demonstrate the
learning capabilities of the ReflectiveAnalyzerAgent.
"""

import sys
from pathlib import Path
from datetime import datetime, timedelta
import random

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.core.supabase_client import SupabaseClient


def generate_test_activities():
    """Generate realistic test agent activities."""
    
    now = datetime.now()
    activities = []
    
    # Sample successful patterns
    successful_patterns = [
        {
            "agent_type": "ArchitectAgent",
            "activity": "planning",
            "metadata": {
                "status": "success",
                "task_description": "Create refactoring plan for dashboard consolidation",
                "task_type": "analysis",
                "trust_score": 0.95,
                "description": "Used incremental approach with clear phases",
                "reasoning": "Breaking down complex task into manageable phases improves success rate"
            },
            "created_at": (now - timedelta(hours=2)).isoformat()
        },
        {
            "agent_type": "ArchitectAgent",
            "activity": "planning",
            "metadata": {
                "status": "success",
                "task_description": "Analyze code conflicts between modules",
                "task_type": "analysis",
                "trust_score": 0.92,
                "description": "Cross-referenced multiple documentation sources",
                "reasoning": "Multiple sources provide better context for conflict detection"
            },
            "created_at": (now - timedelta(hours=5)).isoformat()
        },
        {
            "agent_type": "ArchitectAgent",
            "activity": "planning",
            "metadata": {
                "status": "success",
                "task_description": "Design security architecture for banking app",
                "task_type": "security",
                "trust_score": 0.88,
                "description": "Implemented JWT + RLS with proper role definitions",
                "reasoning": "Defense-in-depth approach with multiple security layers"
            },
            "created_at": (now - timedelta(days=1)).isoformat()
        }
    ]
    
    # Sample failures to learn from
    failures = [
        {
            "agent_type": "ArchitectAgent",
            "activity": "planning",
            "metadata": {
                "status": "failed",
                "task_description": "Create monolithic dashboard in single file",
                "error_message": "File too large, maintainability issues detected",
                "task_type": "planning",
                "error": "Monolithic approach leads to code duplication and maintenance burden",
                "lesson": "Always prefer modular, component-based architecture"
            },
            "created_at": (now - timedelta(hours=3)).isoformat()
        },
        {
            "agent_type": "ArchitectAgent",
            "activity": "planning",
            "metadata": {
                "status": "failed",
                "task_description": "Implement authentication without proper validation",
                "error_message": "Security vulnerability: missing input validation",
                "task_type": "security",
                "error": "Insufficient input validation on authentication endpoints",
                "lesson": "Always validate inputs before processing, especially for auth"
            },
            "created_at": (now - timedelta(hours=8)).isoformat()
        },
        {
            "agent_type": "ArchitectAgent",
            "activity": "planning",
            "metadata": {
                "status": "failed",
                "task_description": "Database schema without foreign key constraints",
                "error_message": "Data integrity issues due to missing constraints",
                "task_type": "database",
                "error": "Missing foreign key constraints led to orphaned records",
                "lesson": "Always define proper constraints and relationships in schema"
            },
            "created_at": (now - timedelta(days=2)).isoformat()
        }
    ]
    
    activities.extend(successful_patterns)
    activities.extend(failures)
    
    # Add some mixed results
    for i in range(5):
        activities.append({
            "agent_type": "ArchitectAgent",
            "activity": "planning",
            "metadata": {
                "status": random.choice(["success", "failed"]),
                "task_description": f"Test task {i+1}",
                "task_type": random.choice(["analysis", "planning", "security"]),
                "trust_score": round(random.uniform(0.6, 0.95), 2)
            },
            "created_at": (now - timedelta(days=random.randint(3, 10))).isoformat()
        })
    
    return activities


def main():
    """Seed the database with test data."""
    print("🌱 Seeding Supabase with test data for ReflectiveAnalyzerAgent...")
    
    try:
        # Initialize Supabase client
        client = SupabaseClient()
        
        if not client.is_available():
            print("❌ Supabase client not available. Check your connection.")
            return False
        
        print("✅ Supabase client connected")
        
        # Generate test data
        activities = generate_test_activities()
        print(f"📝 Generated {len(activities)} test activities")
        
        # Insert in batches
        batch_size = 5
        inserted = 0
        
        for i in range(0, len(activities), batch_size):
            batch = activities[i:i+batch_size]
            try:
                result = client.insert("agent_activities", batch)
                inserted += len(result)
                print(f"✅ Inserted batch {i//batch_size + 1}: {len(result)} records")
            except Exception as e:
                print(f"⚠️ Failed to insert batch {i//batch_size + 1}: {e}")
        
        print(f"\n🎉 Successfully inserted {inserted}/{len(activities)} test activities")
        
        # Verify insertion
        all_activities = client.query("agent_activities", {})
        print(f"📊 Total agent_activities in database: {len(all_activities)}")
        
        # Count by status
        success_count = len([a for a in all_activities if a.get("status") == "success"])
        failed_count = len([a for a in all_activities if a.get("status") == "failed"])
        print(f"✅ Success records: {success_count}")
        print(f"❌ Failed records: {failed_count}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error seeding database: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
