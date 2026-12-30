#!/usr/bin/env python3
"""
Pattern Recognition System
Analyzes feedback data to identify patterns and generate insights
"""

import json
import logging
import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from collections import Counter, defaultdict
import asyncio

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class FeedbackPattern:
    """Discovered feedback pattern"""
    pattern_id: str
    pattern_type: str  # error, feature_request, usability, performance
    frequency: int
    confidence: float  # 0.0-1.0
    description: str
    examples: List[str]
    suggested_actions: List[str]
    first_seen: str
    last_seen: str
    affected_pages: List[str]

@dataclass
class PatternInsight:
    """Generated insight from pattern analysis"""
    insight_id: str
    insight_type: str  # critical_issue, improvement_opportunity, trend
    title: str
    description: str
    impact: str  # high, medium, low
    confidence: float
    supporting_patterns: List[str]
    recommendations: List[str]
    generated_at: str

class PatternRecognitionEngine:
    """Advanced pattern recognition for feedback analysis"""
    
    def __init__(self, project_root: Path):
        self.project_root = project_root
        self.patterns_file = project_root / ".mission_data" / "feedback_patterns.json"
        self.insights_file = project_root / ".mission_data" / "pattern_insights.json"
        self.feedback_data_file = project_root / "data" / "conversation_logs" / "conversations_202603.jsonl"
        
        self.patterns: List[FeedbackPattern] = []
        self.insights: List[PatternInsight] = []
        
        # Pattern detection keywords
        self.error_keywords = [
            'error', 'failed', 'broken', 'crash', 'bug', 'issue', 'problem',
            'not working', 'doesn\'t work', 'unable', 'cannot', 'exception',
            'timeout', 'slow', 'lag', 'freeze', 'stuck'
        ]
        
        self.feature_keywords = [
            'add', 'implement', 'feature', 'functionality', 'capability',
            'wish', 'want', 'need', 'require', 'missing', 'lack',
            'enhancement', 'improvement', 'extension', 'integration'
        ]
        
        self.usability_keywords = [
            'confusing', 'unclear', 'difficult', 'hard', 'complicated',
            'intuitive', 'easy', 'simple', 'user-friendly', ' ux ',
            'interface', 'navigation', 'layout', 'design', 'workflow'
        ]
        
        self.performance_keywords = [
            'slow', 'fast', 'performance', 'speed', 'responsive', 'lag',
            'loading', 'render', 'optimize', 'efficient', 'resource',
            'memory', 'cpu', 'bandwidth', 'latency'
        ]
        
        self._initialize_system()
    
    def _initialize_system(self):
        """Initialize pattern recognition system"""
        self.patterns_file.parent.mkdir(exist_ok=True)
        self.insights_file.parent.mkdir(exist_ok=True)
        
        # Load existing patterns and insights
        self._load_patterns()
        self._load_insights()
        
        logger.info("Pattern Recognition Engine initialized")
    
    def _load_patterns(self):
        """Load existing patterns"""
        try:
            if self.patterns_file.exists():
                with open(self.patterns_file, 'r') as f:
                    data = json.load(f)
                    self.patterns = [FeedbackPattern(**item) for item in data]
                    logger.info(f"Loaded {len(self.patterns)} existing patterns")
        except Exception as e:
            logger.error(f"Error loading patterns: {e}")
            self.patterns = []
    
    def _load_insights(self):
        """Load existing insights"""
        try:
            if self.insights_file.exists():
                with open(self.insights_file, 'r') as f:
                    data = json.load(f)
                    self.insights = [PatternInsight(**item) for item in data]
                    logger.info(f"Loaded {len(self.insights)} existing insights")
        except Exception as e:
            logger.error(f"Error loading insights: {e}")
            self.insights = []
    
    async def analyze_feedback_patterns(self) -> List[FeedbackPattern]:
        """Analyze feedback data to identify patterns"""
        logger.info("Starting feedback pattern analysis...")
        
        if not self.feedback_data_file.exists():
            logger.warning("No feedback data file found")
            return []
        
        # Load feedback data
        feedback_data = await self._load_feedback_data()
        
        if not feedback_data:
            logger.warning("No feedback data available")
            return []
        
        # Analyze patterns
        new_patterns = []
        
        # 1. Error patterns
        error_patterns = await self._detect_error_patterns(feedback_data)
        new_patterns.extend(error_patterns)
        
        # 2. Feature request patterns
        feature_patterns = await self._detect_feature_patterns(feedback_data)
        new_patterns.extend(feature_patterns)
        
        # 3. Usability patterns
        usability_patterns = await self._detect_usability_patterns(feedback_data)
        new_patterns.extend(usability_patterns)
        
        # 4. Performance patterns
        performance_patterns = await self._detect_performance_patterns(feedback_data)
        new_patterns.extend(performance_patterns)
        
        # Merge with existing patterns
        updated_patterns = await self._merge_patterns(new_patterns)
        
        # Save patterns
        self.patterns = updated_patterns
        self._save_patterns()
        
        logger.info(f"Pattern analysis complete. Found {len(new_patterns)} new patterns")
        return updated_patterns
    
    async def _load_feedback_data(self) -> List[Dict[str, Any]]:
        """Load feedback data from file"""
        feedback_data = []
        
        try:
            with open(self.feedback_data_file, 'r') as f:
                for line in f:
                    try:
                        data = json.loads(line.strip())
                        feedback_data.append(data)
                    except json.JSONDecodeError:
                        continue
            
            logger.info(f"Loaded {len(feedback_data)} feedback entries")
            
        except Exception as e:
            logger.error(f"Error loading feedback data: {e}")
        
        return feedback_data
    
    async def _detect_error_patterns(self, feedback_data: List[Dict[str, Any]]) -> List[FeedbackPattern]:
        """Detect error-related patterns"""
        patterns = []
        
        # Group by error types
        error_groups = defaultdict(list)
        
        for entry in feedback_data:
            message = entry.get('message', '').lower()
            page = entry.get('page', 'unknown')
            
            # Check for error keywords
            for keyword in self.error_keywords:
                if keyword in message:
                    error_groups[keyword].append({
                        'message': message,
                        'page': page,
                        'timestamp': entry.get('timestamp', ''),
                        'full_entry': entry
                    })
                    break
        
        # Create patterns from groups
        for error_type, entries in error_groups.items():
            if len(entries) >= 2:  # Minimum frequency
                pattern = FeedbackPattern(
                    pattern_id=f"error_{error_type}_{datetime.now().strftime('%Y%m%d')}",
                    pattern_type="error",
                    frequency=len(entries),
                    confidence=min(len(entries) / 10.0, 1.0),  # Confidence based on frequency
                    description=f"Users reporting '{error_type}' issues",
                    examples=[e['message'][:100] + "..." if len(e['message']) > 100 else e['message'] for e in entries[:3]],
                    suggested_actions=[
                        f"Investigate {error_type} issues",
                        f"Check error logs for {error_type}",
                        f"Implement better error handling for {error_type}"
                    ],
                    first_seen=min(e['timestamp'] for e in entries),
                    last_seen=max(e['timestamp'] for e in entries),
                    affected_pages=list(set(e['page'] for e in entries))
                )
                patterns.append(pattern)
        
        return patterns
    
    async def _detect_feature_patterns(self, feedback_data: List[Dict[str, Any]]) -> List[FeedbackPattern]:
        """Detect feature request patterns"""
        patterns = []
        
        # Group by feature requests
        feature_groups = defaultdict(list)
        
        for entry in feedback_data:
            message = entry.get('message', '').lower()
            page = entry.get('page', 'unknown')
            
            # Check for feature keywords
            for keyword in self.feature_keywords:
                if keyword in message:
                    feature_groups[keyword].append({
                        'message': message,
                        'page': page,
                        'timestamp': entry.get('timestamp', ''),
                        'full_entry': entry
                    })
                    break
        
        # Create patterns from groups
        for feature_type, entries in feature_groups.items():
            if len(entries) >= 2:  # Minimum frequency
                pattern = FeedbackPattern(
                    pattern_id=f"feature_{feature_type}_{datetime.now().strftime('%Y%m%d')}",
                    pattern_type="feature_request",
                    frequency=len(entries),
                    confidence=min(len(entries) / 8.0, 1.0),
                    description=f"Users requesting {feature_type} functionality",
                    examples=[e['message'][:100] + "..." if len(e['message']) > 100 else e['message'] for e in entries[:3]],
                    suggested_actions=[
                        f"Evaluate {feature_type} feature request",
                        f"Assess feasibility of {feature_type}",
                        f"Prioritize {feature_type} in roadmap"
                    ],
                    first_seen=min(e['timestamp'] for e in entries),
                    last_seen=max(e['timestamp'] for e in entries),
                    affected_pages=list(set(e['page'] for e in entries))
                )
                patterns.append(pattern)
        
        return patterns
    
    async def _detect_usability_patterns(self, feedback_data: List[Dict[str, Any]]) -> List[FeedbackPattern]:
        """Detect usability-related patterns"""
        patterns = []
        
        # Group by usability issues
        usability_groups = defaultdict(list)
        
        for entry in feedback_data:
            message = entry.get('message', '').lower()
            page = entry.get('page', 'unknown')
            
            # Check for usability keywords
            for keyword in self.usability_keywords:
                if keyword in message:
                    usability_groups[keyword].append({
                        'message': message,
                        'page': page,
                        'timestamp': entry.get('timestamp', ''),
                        'full_entry': entry
                    })
                    break
        
        # Create patterns from groups
        for usability_type, entries in usability_groups.items():
            if len(entries) >= 2:  # Minimum frequency
                pattern = FeedbackPattern(
                    pattern_id=f"usability_{usability_type}_{datetime.now().strftime('%Y%m%d')}",
                    pattern_type="usability",
                    frequency=len(entries),
                    confidence=min(len(entries) / 6.0, 1.0),
                    description=f"Users reporting {usability_type} issues",
                    examples=[e['message'][:100] + "..." if len(e['message']) > 100 else e['message'] for e in entries[:3]],
                    suggested_actions=[
                        f"Review {usability_type} design",
                        f"Conduct usability testing for {usability_type}",
                        f"Improve {usability_type} user experience"
                    ],
                    first_seen=min(e['timestamp'] for e in entries),
                    last_seen=max(e['timestamp'] for e in entries),
                    affected_pages=list(set(e['page'] for e in entries))
                )
                patterns.append(pattern)
        
        return patterns
    
    async def _detect_performance_patterns(self, feedback_data: List[Dict[str, Any]]) -> List[FeedbackPattern]:
        """Detect performance-related patterns"""
        patterns = []
        
        # Group by performance issues
        performance_groups = defaultdict(list)
        
        for entry in feedback_data:
            message = entry.get('message', '').lower()
            page = entry.get('page', 'unknown')
            
            # Check for performance keywords
            for keyword in self.performance_keywords:
                if keyword in message:
                    performance_groups[keyword].append({
                        'message': message,
                        'page': page,
                        'timestamp': entry.get('timestamp', ''),
                        'full_entry': entry
                    })
                    break
        
        # Create patterns from groups
        for perf_type, entries in performance_groups.items():
            if len(entries) >= 2:  # Minimum frequency
                pattern = FeedbackPattern(
                    pattern_id=f"performance_{perf_type}_{datetime.now().strftime('%Y%m%d')}",
                    pattern_type="performance",
                    frequency=len(entries),
                    confidence=min(len(entries) / 5.0, 1.0),
                    description=f"Users reporting {perf_type} performance issues",
                    examples=[e['message'][:100] + "..." if len(e['message']) > 100 else e['message'] for e in entries[:3]],
                    suggested_actions=[
                        f"Optimize {perf_type} performance",
                        f"Profile {perf_type} bottlenecks",
                        f"Implement {perf_type} improvements"
                    ],
                    first_seen=min(e['timestamp'] for e in entries),
                    last_seen=max(e['timestamp'] for e in entries),
                    affected_pages=list(set(e['page'] for e in entries))
                )
                patterns.append(pattern)
        
        return patterns
    
    async def _merge_patterns(self, new_patterns: List[FeedbackPattern]) -> List[FeedbackPattern]:
        """Merge new patterns with existing ones"""
        # Create lookup for existing patterns
        existing_lookup = {}
        for pattern in self.patterns:
            key = f"{pattern.pattern_type}_{pattern.description}"
            existing_lookup[key] = pattern
        
        # Merge new patterns
        merged_patterns = self.patterns.copy()
        
        for new_pattern in new_patterns:
            key = f"{new_pattern.pattern_type}_{new_pattern.description}"
            
            if key in existing_lookup:
                # Update existing pattern
                existing = existing_lookup[key]
                existing.frequency += new_pattern.frequency
                existing.confidence = min(existing.confidence + 0.1, 1.0)
                existing.last_seen = new_pattern.last_seen
                existing.affected_pages = list(set(existing.affected_pages + new_pattern.affected_pages))
                existing.examples.extend(new_pattern.examples[:2])  # Keep recent examples
            else:
                # Add new pattern
                merged_patterns.append(new_pattern)
        
        return merged_patterns
    
    def _save_patterns(self):
        """Save patterns to file"""
        try:
            with open(self.patterns_file, 'w') as f:
                json.dump([asdict(p) for p in self.patterns], f, indent=2)
            logger.info(f"Saved {len(self.patterns)} patterns")
        except Exception as e:
            logger.error(f"Error saving patterns: {e}")
    
    async def generate_insights(self) -> List[PatternInsight]:
        """Generate insights from patterns"""
        logger.info("Generating insights from patterns...")
        
        insights = []
        
        # 1. Critical issues (high frequency error patterns)
        critical_patterns = [
            p for p in self.patterns 
            if p.pattern_type == "error" and p.frequency >= 3 and p.confidence >= 0.5
        ]
        
        for pattern in critical_patterns:
            insight = PatternInsight(
                insight_id=f"critical_{pattern.pattern_id}",
                insight_type="critical_issue",
                title=f"Critical Issue: {pattern.description}",
                description=f"Users are frequently experiencing {pattern.description}. This requires immediate attention.",
                impact="high",
                confidence=pattern.confidence,
                supporting_patterns=[pattern.pattern_id],
                recommendations=pattern.suggested_actions + [
                    "Create hotfix for this issue",
                    "Communicate workaround to users",
                    "Add to top of development backlog"
                ],
                generated_at=datetime.now().isoformat()
            )
            insights.append(insight)
        
        # 2. Improvement opportunities (frequent feature requests)
        feature_patterns = [
            p for p in self.patterns 
            if p.pattern_type == "feature_request" and p.frequency >= 2
        ]
        
        for pattern in feature_patterns:
            insight = PatternInsight(
                insight_id=f"feature_{pattern.pattern_id}",
                insight_type="improvement_opportunity",
                title=f"Feature Request: {pattern.description}",
                description=f"Multiple users are requesting {pattern.description}. This represents a clear improvement opportunity.",
                impact="medium",
                confidence=pattern.confidence,
                supporting_patterns=[pattern.pattern_id],
                recommendations=pattern.suggested_actions + [
                    "Evaluate development effort",
                    "Consider in next sprint",
                    "Assess business value"
                ],
                generated_at=datetime.now().isoformat()
            )
            insights.append(insight)
        
        # 3. Usability concerns
        usability_patterns = [
            p for p in self.patterns 
            if p.pattern_type == "usability" and p.frequency >= 2
        ]
        
        for pattern in usability_patterns:
            insight = PatternInsight(
                insight_id=f"usability_{pattern.pattern_id}",
                insight_type="improvement_opportunity",
                title=f"Usability Issue: {pattern.description}",
                description=f"Users are reporting {pattern.description}. This impacts user experience.",
                impact="medium",
                confidence=pattern.confidence,
                supporting_patterns=[pattern.pattern_id],
                recommendations=pattern.suggested_actions + [
                    "Conduct user testing",
                    "Review UX design principles",
                    "Consider redesign"
                ],
                generated_at=datetime.now().isoformat()
            )
            insights.append(insight)
        
        # 4. Performance trends
        performance_patterns = [
            p for p in self.patterns 
            if p.pattern_type == "performance" and p.frequency >= 2
        ]
        
        for pattern in performance_patterns:
            insight = PatternInsight(
                insight_id=f"performance_{pattern.pattern_id}",
                insight_type="improvement_opportunity",
                title=f"Performance Issue: {pattern.description}",
                description=f"Users are experiencing {pattern.description}. This affects system performance.",
                impact="high" if pattern.frequency >= 3 else "medium",
                confidence=pattern.confidence,
                supporting_patterns=[pattern.pattern_id],
                recommendations=pattern.suggested_actions + [
                    "Profile performance bottlenecks",
                    "Implement caching",
                    "Optimize database queries"
                ],
                generated_at=datetime.now().isoformat()
            )
            insights.append(insight)
        
        # Save insights
        self.insights = insights
        self._save_insights()
        
        logger.info(f"Generated {len(insights)} insights")
        return insights
    
    def _save_insights(self):
        """Save insights to file"""
        try:
            with open(self.insights_file, 'w') as f:
                json.dump([asdict(i) for i in self.insights], f, indent=2)
            logger.info(f"Saved {len(self.insights)} insights")
        except Exception as e:
            logger.error(f"Error saving insights: {e}")
    
    def get_pattern_summary(self) -> Dict[str, Any]:
        """Get summary of all patterns"""
        if not self.patterns:
            return {"message": "No patterns found"}
        
        # Group patterns by type
        pattern_types = Counter(p.pattern_type for p in self.patterns)
        
        # Get high-impact patterns
        high_impact = [p for p in self.patterns if p.confidence >= 0.7]
        
        # Get most recent patterns
        recent_patterns = sorted(
            self.patterns, 
            key=lambda p: p.last_seen, 
            reverse=True
        )[:10]
        
        return {
            "total_patterns": len(self.patterns),
            "pattern_types": dict(pattern_types),
            "high_impact_patterns": len(high_impact),
            "most_recent_patterns": [
                {
                    "type": p.pattern_type,
                    "description": p.description,
                    "frequency": p.frequency,
                    "confidence": p.confidence,
                    "last_seen": p.last_seen
                }
                for p in recent_patterns
            ]
        }
    
    def get_insight_summary(self) -> Dict[str, Any]:
        """Get summary of all insights"""
        if not self.insights:
            return {"message": "No insights generated"}
        
        # Group insights by type
        insight_types = Counter(i.insight_type for i in self.insights)
        
        # Group by impact
        impact_levels = Counter(i.impact for i in self.insights)
        
        # Get high-priority insights
        high_priority = [i for i in self.insights if i.impact == "high"]
        
        return {
            "total_insights": len(self.insights),
            "insight_types": dict(insight_types),
            "impact_distribution": dict(impact_levels),
            "high_priority_insights": len(high_priority),
            "recent_insights": [
                {
                    "type": i.insight_type,
                    "title": i.title,
                    "impact": i.impact,
                    "confidence": i.confidence,
                    "generated_at": i.generated_at
                }
                for i in sorted(self.insights, key=lambda x: x.generated_at, reverse=True)[:10]
            ]
        }

# CLI interface
async def main():
    """Main pattern recognition interface"""
    import sys
    
    project_root = Path(__file__).parent.parent.parent
    engine = PatternRecognitionEngine(project_root)
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "analyze":
            # Analyze feedback patterns
            patterns = await engine.analyze_feedback_patterns()
            insights = await engine.generate_insights()
            
            print(f"Pattern Analysis Complete:")
            print(f"- Patterns found: {len(patterns)}")
            print(f"- Insights generated: {len(insights)}")
            
            # Show summary
            pattern_summary = engine.get_pattern_summary()
            print(f"\nPattern Summary:")
            print(json.dumps(pattern_summary, indent=2))
            
            insight_summary = engine.get_insight_summary()
            print(f"\nInsight Summary:")
            print(json.dumps(insight_summary, indent=2))
            
        elif command == "patterns":
            # Show existing patterns
            summary = engine.get_pattern_summary()
            print(json.dumps(summary, indent=2))
            
        elif command == "insights":
            # Show existing insights
            summary = engine.get_insight_summary()
            print(json.dumps(summary, indent=2))
    else:
        print("Usage:")
        print("  python3 src/ai/pattern_recognition.py analyze  # Analyze feedback and generate insights")
        print("  python3 src/ai/pattern_recognition.py patterns # Show existing patterns")
        print("  python3 src/ai/pattern_recognition.py insights # Show existing insights")

if __name__ == "__main__":
    asyncio.run(main())
