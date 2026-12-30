#!/usr/bin/env python3
"""
📚 Study Engine - Proactive Learning System
"Transforms raw data → structured curriculum → agent training"

Crawl → Curate → Structure → Train → Validate → Iterate
"""

import asyncio
import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Set
import hashlib


class TeachableCategory(Enum):
    """Categories of teachable moments"""
    ERROR_PATTERN = "error_pattern"           # Recurring errors
    KNOWLEDGE_GAP = "knowledge_gap"           # Unknown concepts
    OPTIMIZATION = "optimization"             # Performance issues
    BEST_PRACTICE = "best_practice"           # Pattern violations
    SECURITY = "security"                     # Security concerns
    REFACTORING = "refactoring"               # Code smells
    ARCHITECTURE = "architecture"             # Design patterns


@dataclass
class TeachableMoment:
    """A single teachable moment extracted from data"""
    
    moment_id: str
    category: TeachableCategory
    source: str                          # Where found (file/log/etc)
    description: str
    severity: str                        # critical, high, medium, low
    context: Dict[str, Any] = field(default_factory=dict)
    related_concepts: List[str] = field(default_factory=list)
    suggested_learning: List[str] = field(default_factory=list)
    extracted_at: datetime = field(default_factory=datetime.now)
    confidence: float = 0.0              # ML confidence score
    
    def __post_init__(self):
        if not self.moment_id:
            content = f"{self.category.value}:{self.source}:{self.description}"
            self.moment_id = hashlib.md5(content.encode()).hexdigest()[:12]


@dataclass
class CurriculumModule:
    """A structured learning module"""
    
    module_id: str
    title: str
    description: str
    difficulty: str                      # beginner, intermediate, advanced
    estimated_minutes: int
    teachable_moments: List[TeachableMoment]
    learning_objectives: List[str]
    prerequisites: List[str]
    exercises: List[Dict[str, Any]] = field(default_factory=list)
    validation_criteria: List[str] = field(default_factory=list)
    

class DataSourceCrawler:
    """Crawls various data sources for teachable moments"""
    
    def __init__(self, workspace_path: Path):
        self.workspace = workspace_path
        self.crawl_results: List[Dict] = []
        
    async def crawl_all(self) -> Dict[str, List[Dict]]:
        """Crawl all data sources"""
        print("\n🔍 CRAWL: Scanning all data sources...")
        
        results = {
            "files": await self._crawl_files(),
            "logs": await self._crawl_logs(),
            "conversations": await self._crawl_conversations(),
            "metrics": await self._crawl_metrics(),
            "errors": await self._crawl_error_patterns(),
        }
        
        total_items = sum(len(v) for v in results.values())
        print(f"   ✅ Crawled {total_items} items from {len(results)} sources")
        
        return results
    
    async def _crawl_files(self) -> List[Dict]:
        """Crawl code files for patterns"""
        files = []
        patterns_to_watch = [
            (r"TODO|FIXME|XXX|HACK", "code_debt"),
            (r"try:\s*\n.*except.*pass", "silent_error"),
            (r"print\s*\([^)]*\)", "debug_output"),
            (r"#.*deprecated|#.*obsolete", "deprecated_code"),
            (r"class.*Agent|def.*agent", "agent_definition"),
        ]
        
        for py_file in self.workspace.rglob("*.py"):
            if ".venv" in str(py_file) or "node_modules" in str(py_file):
                continue
                
            try:
                content = py_file.read_text()
                for pattern, category in patterns_to_watch:
                    matches = re.finditer(pattern, content, re.IGNORECASE)
                    for match in matches:
                        files.append({
                            "source": str(py_file.relative_to(self.workspace)),
                            "category": category,
                            "line": content[:match.start()].count("\n") + 1,
                            "snippet": content[max(0, match.start()-30):match.end()+30],
                            "type": "code_pattern",
                        })
            except Exception:
                continue
        
        print(f"   📁 Files: {len(files)} patterns found")
        return files
    
    async def _crawl_logs(self) -> List[Dict]:
        """Crawl log files for error patterns"""
        logs = []
        log_paths = [
            self.workspace / "logs",
            self.workspace / ".knowledge",
            self.workspace / "data",
        ]
        
        error_patterns = [
            (r"Error|Exception|Traceback", "error"),
            (r"Timeout|Connection refused|Failed to connect", "connectivity"),
            (r"MemoryError|Resource exhausted", "resource"),
            (r"Permission denied|Access denied", "permission"),
            (r"Loop detected|Circular", "loop"),
        ]
        
        for log_dir in log_paths:
            if not log_dir.exists():
                continue
            for log_file in log_dir.rglob("*.log"):
                try:
                    content = log_file.read_text()
                    for pattern, error_type in error_patterns:
                        matches = re.finditer(pattern, content, re.IGNORECASE)
                        for match in matches:
                            logs.append({
                                "source": str(log_file.relative_to(self.workspace)),
                                "error_type": error_type,
                                "line": content[:match.start()].count("\n") + 1,
                                "message": content[max(0, match.start()-50):match.end()+50],
                                "type": "log_error",
                            })
                except Exception:
                    continue
        
        print(f"   📋 Logs: {len(logs)} error patterns found")
        return logs
    
    async def _crawl_conversations(self) -> List[Dict]:
        """Crawl conversation logs for learning opportunities"""
        conversations = []
        conv_path = self.workspace / "data" / "conversation_logs"
        
        if not conv_path.exists():
            print(f"   💬 Conversations: 0 (no log dir)")
            return conversations
        
        # Look for patterns in conversations
        learning_indicators = [
            (r"don't know|not sure|unclear|confused", "knowledge_gap"),
            (r"how (do|can|should) I|what is|explain", "question"),
            (r"learn|study|understand", "learning_intent"),
            (r"fix|solve|resolve", "problem_solving"),
            (r"improve|optimize|better", "improvement"),
        ]
        
        for conv_file in conv_path.glob("*.jsonl"):
            try:
                with open(conv_file) as f:
                    for line in f:
                        try:
                            msg = json.loads(line)
                            content = msg.get("content", "")
                            
                            for pattern, category in learning_indicators:
                                if re.search(pattern, content, re.IGNORECASE):
                                    conversations.append({
                                        "source": str(conv_file.name),
                                        "category": category,
                                        "content_preview": content[:100],
                                        "timestamp": msg.get("timestamp"),
                                        "type": "conversation",
                                    })
                        except json.JSONDecodeError:
                            continue
            except Exception:
                continue
        
        print(f"   💬 Conversations: {len(conversations)} learning indicators")
        return conversations
    
    async def _crawl_metrics(self) -> List[Dict]:
        """Crawl metrics for performance issues"""
        metrics = []
        
        # Check for performance metrics files
        metrics_paths = [
            self.workspace / ".learning_data" / "learning_metrics.json",
            self.workspace / "performance_results" / "performance_history.json",
        ]
        
        for metrics_file in metrics_paths:
            if metrics_file.exists():
                try:
                    data = json.loads(metrics_file.read_text())
                    # Look for low performance indicators
                    if isinstance(data, dict):
                        for key, value in data.items():
                            if isinstance(value, (int, float)):
                                if "error_rate" in key and value > 0.1:
                                    metrics.append({
                                        "source": str(metrics_file.name),
                                        "metric": key,
                                        "value": value,
                                        "issue": "high_error_rate",
                                        "type": "metric",
                                    })
                                elif "success_rate" in key and value < 0.8:
                                    metrics.append({
                                        "source": str(metrics_file.name),
                                        "metric": key,
                                        "value": value,
                                        "issue": "low_success_rate",
                                        "type": "metric",
                                    })
                except Exception:
                    continue
        
        print(f"   📊 Metrics: {len(metrics)} performance issues")
        return metrics
    
    async def _crawl_error_patterns(self) -> List[Dict]:
        """Crawl for recurring error patterns"""
        errors = []
        
        # Check knowledge base for error patterns
        kb_path = self.workspace / ".knowledge"
        if kb_path.exists():
            for error_file in kb_path.rglob("failure_*.json"):
                try:
                    data = json.loads(error_file.read_text())
                    errors.append({
                        "source": str(error_file.name),
                        "error_type": data.get("error_type", "unknown"),
                        "error_message": data.get("error", "")[:100],
                        "context": data.get("context", {}),
                        "type": "error_pattern",
                    })
                except Exception:
                    continue
        
        print(f"   ❌ Error Patterns: {len(errors)} failures cataloged")
        return errors


class TeachableMomentExtractor:
    """Extracts teachable moments from crawled data"""
    
    def __init__(self):
        self.extracted: List[TeachableMoment] = []
        
    def extract_all(self, crawled_data: Dict[str, List[Dict]]) -> List[TeachableMoment]:
        """Extract teachable moments from all crawled data"""
        print("\n🎯 CURATE: Extracting teachable moments...")
        
        moments = []
        
        # Process each data source
        for source_type, items in crawled_data.items():
            for item in items:
                moment = self._extract_from_item(item, source_type)
                if moment and moment.confidence > 0.3:  # Threshold
                    moments.append(moment)
        
        # Deduplicate by moment_id
        seen_ids = set()
        unique_moments = []
        for m in moments:
            if m.moment_id not in seen_ids:
                seen_ids.add(m.moment_id)
                unique_moments.append(m)
        
        # Sort by severity and confidence
        severity_order = {"critical": 0, "high": 1, "medium": 2, "low": 3}
        unique_moments.sort(
            key=lambda m: (severity_order.get(m.severity, 4), -m.confidence)
        )
        
        self.extracted = unique_moments
        
        # Print summary by category
        by_category = {}
        for m in unique_moments:
            by_category.setdefault(m.category.value, []).append(m)
        
        print(f"   ✅ Extracted {len(unique_moments)} unique moments:")
        for cat, items in by_category.items():
            print(f"      • {cat}: {len(items)}")
        
        return unique_moments
    
    def _extract_from_item(self, item: Dict, source_type: str) -> Optional[TeachableMoment]:
        """Extract a single teachable moment from a data item"""
        
        # Map item type to category
        category_map = {
            "code_pattern": TeachableCategory.BEST_PRACTICE,
            "log_error": TeachableCategory.ERROR_PATTERN,
            "conversation": TeachableCategory.KNOWLEDGE_GAP,
            "metric": TeachableCategory.OPTIMIZATION,
            "error_pattern": TeachableCategory.ERROR_PATTERN,
        }
        
        category = category_map.get(item.get("type"), TeachableCategory.KNOWLEDGE_GAP)
        
        # Determine severity
        severity = self._calculate_severity(item, category)
        
        # Build description
        description = self._build_description(item)
        
        # Suggest learning topics
        suggested_learning = self._suggest_learning(item, category)
        
        # Calculate confidence
        confidence = self._calculate_confidence(item)
        
        return TeachableMoment(
            moment_id="",
            category=category,
            source=f"{source_type}:{item.get('source', 'unknown')}",
            description=description,
            severity=severity,
            context=item,
            related_concepts=suggested_learning,
            suggested_learning=suggested_learning,
            confidence=confidence,
        )
    
    def _calculate_severity(self, item: Dict, category: TeachableCategory) -> str:
        """Calculate severity based on item content"""
        content = json.dumps(item).lower()
        
        critical_indicators = ["security", "permission denied", "critical", "loop detected"]
        high_indicators = ["error", "exception", "timeout", "failed"]
        
        if any(ind in content for ind in critical_indicators):
            return "critical"
        if any(ind in content for ind in high_indicators):
            return "high"
        if category == TeachableCategory.KNOWLEDGE_GAP:
            return "medium"
        return "low"
    
    def _build_description(self, item: Dict) -> str:
        """Build human-readable description"""
        item_type = item.get("type", "unknown")
        
        if item_type == "code_pattern":
            return f"Code pattern found: {item.get('category', 'unknown')} at {item.get('source')}:{item.get('line')}"
        elif item_type == "log_error":
            return f"Error pattern: {item.get('error_type')} in {item.get('source')}"
        elif item_type == "conversation":
            return f"Learning opportunity: {item.get('category')} - {item.get('content_preview', '')[:50]}"
        elif item_type == "metric":
            return f"Performance issue: {item.get('issue')} - {item.get('metric')}={item.get('value')}"
        elif item_type == "error_pattern":
            return f"Recurring error: {item.get('error_type')}"
        
        return f"Pattern found in {item.get('source', 'unknown')}"
    
    def _suggest_learning(self, item: Dict, category: TeachableCategory) -> List[str]:
        """Suggest learning topics based on item"""
        suggestions = []
        
        content = json.dumps(item).lower()
        
        # Map content to learning topics
        topic_map = {
            "error handling": ["exception_handling", "defensive_programming"],
            "timeout": ["async_programming", "timeout_patterns"],
            "memory": ["memory_optimization", "resource_management"],
            "loop": ["loop_prevention", "concurrency_patterns"],
            "security": ["security_best_practices", "input_validation"],
            "deprecated": ["code_modernization", "refactoring"],
            "agent": ["agent_architecture", "swarm_patterns"],
        }
        
        for keyword, topics in topic_map.items():
            if keyword in content:
                suggestions.extend(topics)
        
        # Default suggestions based on category
        if not suggestions:
            defaults = {
                TeachableCategory.ERROR_PATTERN: ["error_handling", "debugging"],
                TeachableCategory.KNOWLEDGE_GAP: ["concept_research", "eli5_learning"],
                TeachableCategory.OPTIMIZATION: ["performance_tuning", "profiling"],
                TeachableCategory.BEST_PRACTICE: ["code_quality", "clean_code"],
                TeachableCategory.SECURITY: ["security_patterns", "secure_coding"],
                TeachableCategory.ARCHITECTURE: ["design_patterns", "system_design"],
            }
            suggestions = defaults.get(category, ["general_learning"])
        
        return list(set(suggestions))  # Deduplicate
    
    def _calculate_confidence(self, item: Dict) -> float:
        """Calculate confidence score for extraction"""
        confidence = 0.5  # Base confidence
        
        # Boost for specific indicators
        content = json.dumps(item).lower()
        
        if "error" in content or "exception" in content:
            confidence += 0.2
        if "recurring" in content or "pattern" in content:
            confidence += 0.15
        if item.get("type") == "error_pattern":
            confidence += 0.2
        
        # Reduce for vague items
        if len(content) < 50:
            confidence -= 0.1
        
        return min(1.0, max(0.0, confidence))


class CurriculumBuilder:
    """Builds structured curriculum from teachable moments"""
    
    def build_curriculum(
        self, moments: List[TeachableMoment], max_modules: int = 5
    ) -> List[CurriculumModule]:
        """Build curriculum from teachable moments"""
        print("\n📚 STRUCTURE: Building curriculum...")
        
        if not moments:
            print("   ⚠️ No teachable moments to structure")
            return []
        
        # Group moments by category
        by_category: Dict[TeachableCategory, List[TeachableMoment]] = {}
        for m in moments:
            by_category.setdefault(m.category, []).append(m)
        
        modules = []
        
        # Create a module for each category (up to max)
        for category, cat_moments in list(by_category.items())[:max_modules]:
            module = self._create_module_for_category(category, cat_moments)
            modules.append(module)
        
        print(f"   ✅ Built {len(modules)} curriculum modules:")
        for mod in modules:
            print(f"      • {mod.title} ({mod.difficulty}, {mod.estimated_minutes}min)")
        
        return modules
    
    def _create_module_for_category(
        self, category: TeachableCategory, moments: List[TeachableMoment]
    ) -> CurriculumModule:
        """Create a curriculum module for a category"""
        
        # Determine difficulty based on severity distribution
        critical_count = sum(1 for m in moments if m.severity == "critical")
        high_count = sum(1 for m in moments if m.severity == "high")
        
        if critical_count > 0:
            difficulty = "advanced"
        elif high_count > 2:
            difficulty = "intermediate"
        else:
            difficulty = "beginner"
        
        # Estimate time
        estimated_minutes = max(15, len(moments) * 5)
        
        # Build title and description
        titles = {
            TeachableCategory.ERROR_PATTERN: "Error Handling Masterclass",
            TeachableCategory.KNOWLEDGE_GAP: "Knowledge Gap Resolution",
            TeachableCategory.OPTIMIZATION: "Performance Optimization",
            TeachableCategory.BEST_PRACTICE: "Best Practices Deep Dive",
            TeachableCategory.SECURITY: "Security Patterns",
            TeachableCategory.REFACTORING: "Code Modernization",
            TeachableCategory.ARCHITECTURE: "Architectural Patterns",
        }
        
        title = titles.get(category, f"{category.value.replace('_', ' ').title()} Study")
        
        # Collect learning objectives
        objectives = set()
        for m in moments:
            objectives.update(m.suggested_learning)
        
        # Create module
        module_id = f"mod_{category.value}_{datetime.now().strftime('%Y%m%d')}"
        
        return CurriculumModule(
            module_id=module_id,
            title=title,
            description=f"Address {len(moments)} {category.value.replace('_', ' ')} patterns",
            difficulty=difficulty,
            estimated_minutes=estimated_minutes,
            teachable_moments=moments,
            learning_objectives=list(objectives)[:5],  # Top 5
            prerequisites=self._infer_prerequisites(category),
            validation_criteria=[
                "Demonstrate understanding of core concepts",
                "Apply patterns to similar situations",
                "Identify and fix related issues",
            ],
        )
    
    def _infer_prerequisites(self, category: TeachableCategory) -> List[str]:
        """Infer prerequisites based on category"""
        prereqs = {
            TeachableCategory.ERROR_PATTERN: ["basic_python", "exception_syntax"],
            TeachableCategory.KNOWLEDGE_GAP: ["research_skills", "eli5_method"],
            TeachableCategory.OPTIMIZATION: ["profiling_basics", "complexity_analysis"],
            TeachableCategory.BEST_PRACTICE: ["code_reading", "pattern_recognition"],
            TeachableCategory.SECURITY: ["security_fundamentals", "threat_modeling"],
            TeachableCategory.REFACTORING: ["code_smells", "testing_basics"],
            TeachableCategory.ARCHITECTURE: ["design_principles", "system_thinking"],
        }
        return prereqs.get(category, [])


class StudyEngine:
    """
    📚 Study Engine - Proactive Learning System
    
    6-Phase Pipeline:
    1. CRAWL: Scan files, logs, conversations, metrics
    2. CURATE: Extract "teachable moments"
    3. STRUCTURE: Build curriculum
    4. TRAIN: Feed LearningAgent with structured content
    5. VALIDATE: Measure improvement
    6. ITERATE: Adjust based on success
    """
    
    def __init__(self, workspace_path: Optional[Path] = None):
        self.workspace = workspace_path or Path.cwd()
        
        # Sub-components
        self.crawler = DataSourceCrawler(self.workspace)
        self.extractor = TeachableMomentExtractor()
        self.curriculum_builder = CurriculumBuilder()
        
        # State
        self.last_crawl: Optional[datetime] = None
        self.last_curriculum: List[CurriculumModule] = []
        self.improvement_metrics: List[Dict] = []
        
        # Storage
        self.study_data_path = self.workspace / ".knowledge" / "study_engine"
        self.study_data_path.mkdir(parents=True, exist_ok=True)
    
    async def run_study_cycle(self) -> Dict[str, Any]:
        """Run a complete study cycle"""
        print("\n" + "="*60)
        print("📚 STUDY ENGINE - Running Learning Cycle")
        print("="*60)
        
        start_time = datetime.now()
        
        # Phase 1: CRAWL
        crawled_data = await self.crawler.crawl_all()
        
        # Phase 2: CURATE
        teachable_moments = self.extractor.extract_all(crawled_data)
        
        # Phase 3: STRUCTURE
        curriculum = self.curriculum_builder.build_curriculum(teachable_moments)
        self.last_curriculum = curriculum
        
        # Save results
        await self._save_results(crawled_data, teachable_moments, curriculum)
        
        duration = (datetime.now() - start_time).total_seconds()
        
        result = {
            "cycle_completed": True,
            "duration_seconds": duration,
            "sources_crawled": len(crawled_data),
            "items_found": sum(len(v) for v in crawled_data.values()),
            "teachable_moments": len(teachable_moments),
            "curriculum_modules": len(curriculum),
            "modules": [
                {
                    "id": m.module_id,
                    "title": m.title,
                    "difficulty": m.difficulty,
                    "moments": len(m.teachable_moments),
                }
                for m in curriculum
            ],
            "timestamp": datetime.now().isoformat(),
        }
        
        print("\n" + "="*60)
        print(f"✅ Study Cycle Complete: {len(curriculum)} modules ready")
        print(f"⏱️  Duration: {duration:.1f}s")
        print("="*60)
        
        return result
    
    async def _save_results(
        self,
        crawled: Dict[str, List[Dict]],
        moments: List[TeachableMoment],
        curriculum: List[CurriculumModule],
    ):
        """Save study results to disk"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save teachable moments
        moments_file = self.study_data_path / f"moments_{timestamp}.json"
        moments_data = [
            {
                "id": m.moment_id,
                "category": m.category.value,
                "source": m.source,
                "description": m.description,
                "severity": m.severity,
                "confidence": m.confidence,
                "suggested_learning": m.suggested_learning,
            }
            for m in moments
        ]
        moments_file.write_text(json.dumps(moments_data, indent=2))
        
        # Save curriculum
        curriculum_file = self.study_data_path / f"curriculum_{timestamp}.json"
        curriculum_data = [
            {
                "id": m.module_id,
                "title": m.title,
                "description": m.description,
                "difficulty": m.difficulty,
                "estimated_minutes": m.estimated_minutes,
                "objectives": m.learning_objectives,
                "moment_count": len(m.teachable_moments),
            }
            for m in curriculum
        ]
        curriculum_file.write_text(json.dumps(curriculum_data, indent=2))
        
        print(f"\n💾 Saved to {self.study_data_path}")
        print(f"   • Teachable moments: {moments_file.name}")
        print(f"   • Curriculum: {curriculum_file.name}")
    
    def get_curriculum_for_learning_agent(self) -> List[Dict]:
        """Get curriculum formatted for LearningAgent consumption"""
        return [
            {
                "module_id": m.module_id,
                "title": m.title,
                "goal": f"Master: {m.title}",
                "unknown_concepts": m.learning_objectives,
                "difficulty": m.difficulty,
                "estimated_minutes": m.estimated_minutes,
                "teachable_moments": [
                    {
                        "description": tm.description,
                        "category": tm.category.value,
                        "severity": tm.severity,
                    }
                    for tm in m.teachable_moments[:3]  # Top 3 per module
                ],
            }
            for m in self.last_curriculum
        ]
    
    def get_status(self) -> Dict[str, Any]:
        """Get current study engine status"""
        return {
            "last_crawl": self.last_crawl.isoformat() if self.last_crawl else None,
            "curriculum_modules_ready": len(self.last_curriculum),
            "study_data_path": str(self.study_data_path),
            "improvement_cycles": len(self.improvement_metrics),
        }


# Convenience function for quick usage
async def run_study_engine(workspace_path: Optional[Path] = None) -> Dict[str, Any]:
    """
    🎓 Quick entry point: Run study engine cycle
    
    Example:
        result = await run_study_engine(Path("/path/to/workspace"))
        print(f"Generated {result['curriculum_modules']} learning modules")
    """
    engine = StudyEngine(workspace_path)
    return await engine.run_study_cycle()


if __name__ == "__main__":
    # Demo run
    async def demo():
        print("\n🍷 Study Engine Demo")
        print("Testing proactive learning system...\n")
        
        engine = StudyEngine()
        result = await engine.run_study_cycle()
        
        print("\n📊 Results:")
        print(f"   Items found: {result['items_found']}")
        print(f"   Teachable moments: {result['teachable_moments']}")
        print(f"   Curriculum modules: {result['curriculum_modules']}")
        
        if result['modules']:
            print("\n📚 Generated Modules:")
            for mod in result['modules']:
                print(f"   • [{mod['difficulty'].upper()}] {mod['title']}")
                print(f"     ({mod['moments']} moments)")
    
    asyncio.run(demo())
