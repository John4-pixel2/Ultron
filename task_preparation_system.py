#!/usr/bin/env python3
"""
🎯 TASK PREPARATION SYSTEM FOR MASTERSCHOOL ASSIGNMENTS
=================================================================
Intelligente Aufgaben-Vorbereitung mit automatischer Lösungs-Generierung
"""

import json
import logging
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from enum import Enum

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('task_preparation_system.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class TaskType(Enum):
    """Aufgaben-Typen"""
    CODING = "coding"
    ANALYSIS = "analysis"
    DESIGN = "design"
    DEBUG = "debug"
    IMPLEMENTATION = "implementation"
    OPTIMIZATION = "optimization"

class DifficultyLevel(Enum):
    """Schwierigkeits-Level"""
    BEGINNER = "beginner"
    INTERMEDIATE = "intermediate"
    ADVANCED = "advanced"
    EXPERT = "expert"

@dataclass
class TaskSpecification:
    """Detaillierte Aufgaben-Spezifikation"""
    task_id: str
    title: str
    description: str
    task_type: TaskType
    difficulty: DifficultyLevel
    requirements: List[str]
    constraints: List[str]
    expected_output: str
    context: Dict[str, Any]
    time_estimate: int  # Minuten
    resources: List[str]
    examples: List[Dict[str, Any]]

@dataclass
class SolutionTemplate:
    """Vordefinierte Lösungs-Vorlage"""
    template_id: str
    task_type: TaskType
    difficulty: DifficultyLevel
    approach: str
    steps: List[str]
    code_template: Optional[str]
    resources: List[str]
    success_criteria: List[str]
    common_pitfalls: List[str]

class TaskPreparationSystem:
    """
    🎯 Intelligentes Task Preparation System
    
    Extrahiert Aufgaben aus Lektionen und bereitet Lösungsansätze vor
    """
    
    def __init__(self):
        self.workspace_path = Path.cwd()
        self.task_templates = self._load_solution_templates()
        self.pattern_recognition = self._initialize_pattern_recognition()
        self.knowledge_base = {}
        
        logger.info("🎯 Task Preparation System initialized")
    
    def _load_solution_templates(self) -> Dict[str, SolutionTemplate]:
        """Lade vordefinierte Lösungs-Templates"""
        
        templates = {
            # Python Coding Templates
            "python_beginner": SolutionTemplate(
                template_id="python_beginner",
                task_type=TaskType.CODING,
                difficulty=DifficultyLevel.BEGINNER,
                approach="Step-by-step Python implementation",
                steps=[
                    "1. Understand the problem requirements",
                    "2. Plan the algorithm/approach",
                    "3. Write basic Python code",
                    "4. Test with sample inputs",
                    "5. Refine and optimize"
                ],
                code_template="""
# Solution for {task_title}
def solve():
    \"\"\"Solve the {task_description}\"\"\"
    
    # Step 1: Understand requirements
    # TODO: Add your understanding here
    
    # Step 2: Plan algorithm
    # TODO: Add algorithm plan here
    
    # Step 3: Implement solution
    def main_logic():
        # TODO: Add main implementation
        pass
    
    # Step 4: Test solution
    def test_solution():
        # TODO: Add test cases
        pass
    
    return main_logic()

if __name__ == "__main__":
    result = solve()
    print(result)
                """,
                resources=["Python documentation", "Built-in functions", "Basic algorithms"],
                success_criteria=["Code runs without errors", "Produces correct output", "Follows requirements"],
                common_pitfalls=["Syntax errors", "Logic errors", "Missing edge cases"]
            ),
            
            "python_intermediate": SolutionTemplate(
                template_id="python_intermediate",
                task_type=TaskType.CODING,
                difficulty=DifficultyLevel.INTERMEDIATE,
                approach="Object-oriented Python with error handling",
                steps=[
                    "1. Analyze problem complexity",
                    "2. Design class structure",
                    "3. Implement with OOP principles",
                    "4. Add error handling",
                    "5. Optimize performance",
                    "6. Write comprehensive tests"
                ],
                code_template="""
# Intermediate Python Solution for {task_title}
import logging
from typing import List, Dict, Any, Optional

class Solution:
    \"\"\"Advanced solution class for {task_description}\"\"\"
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.data = None
    
    def analyze_input(self, input_data: Any) -> Dict[str, Any]:
        \"\"\"Analyze and validate input data\"\"\"
        # TODO: Add input analysis
        return {"valid": True, "type": type(input_data).__name__}
    
    def solve(self, input_data: Any) -> Any:
        \"\"\"Main solving method\"\"\"
        try:
            # Step 1: Input validation
            validation = self.analyze_input(input_data)
            if not validation["valid"]:
                raise ValueError(f"Invalid input: {validation}")
            
            # Step 2: Core algorithm
            result = self._core_algorithm(input_data)
            
            # Step 3: Post-processing
            return self._post_process(result)
            
        except Exception as e:
            self.logger.error(f"Error in solve: {e}")
            raise
    
    def _core_algorithm(self, data: Any) -> Any:
        \"\"\"Implement core solution logic\"\"\"
        # TODO: Add core algorithm implementation
        pass
    
    def _post_process(self, result: Any) -> Any:
        \"\"\"Post-process results\"\"\"
        # TODO: Add post-processing logic
        return result

def main():
    \"\"\"Main execution function\"\"\"
    solution = Solution()
    
    # TODO: Add input data
    input_data = None
    
    try:
        result = solution.solve(input_data)
        print(f"Success: {result}")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
                """,
                resources=["Advanced Python", "OOP principles", "Error handling patterns", "Performance optimization"],
                success_criteria=["Clean OOP design", "Comprehensive error handling", "Optimized performance", "Full test coverage"],
                common_pitfalls=["Poor class design", "Inadequate error handling", "Performance bottlenecks", "Insufficient testing"]
            ),
            
            # Data Analysis Templates
            "data_analysis": SolutionTemplate(
                template_id="data_analysis",
                task_type=TaskType.ANALYSIS,
                difficulty=DifficultyLevel.INTERMEDIATE,
                approach="Systematic data analysis with visualization",
                steps=[
                    "1. Load and explore data",
                    "2. Clean and preprocess data",
                    "3. Perform exploratory analysis",
                    "4. Create visualizations",
                    "5. Generate insights and conclusions"
                ],
                code_template="""
# Data Analysis Solution for {task_title}
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from typing import Dict, Any, List

class DataAnalyzer:
    \"\"\"Systematic data analysis class\"\"\"
    
    def __init__(self, data_path: str):
        self.data_path = data_path
        self.data = None
        self.insights = []
    
    def load_data(self) -> bool:
        \"\"\"Load and validate data\"\"\"
        try:
            # TODO: Load data based on file type
            self.data = pd.read_csv(self.data_path)  # or other format
            return True
        except Exception as e:
            print(f"Error loading data: {e}")
            return False
    
    def explore_data(self) -> Dict[str, Any]:
        \"\"\"Exploratory data analysis\"\"\"
        if self.data is None:
            return {}
        
        # TODO: Add exploratory analysis
        return {
            "shape": self.data.shape,
            "columns": self.data.columns.tolist(),
            "dtypes": self.data.dtypes.to_dict(),
            "missing_values": self.data.isnull().sum().to_dict(),
            "summary_stats": self.data.describe().to_dict()
        }
    
    def clean_data(self) -> bool:
        \"\"\"Clean and preprocess data\"\"\"
        try:
            # TODO: Add data cleaning steps
            # Handle missing values
            # Remove duplicates
            # Fix data types
            return True
        except Exception as e:
            print(f"Error cleaning data: {e}")
            return False
    
    def analyze_patterns(self) -> Dict[str, Any]:
        \"\"\"Analyze patterns and relationships\"\"\"
        # TODO: Add pattern analysis
        return {}
    
    def create_visualizations(self) -> List[str]:
        \"\"\"Create meaningful visualizations\"\"\"
        # TODO: Add visualization code
        return []
    
    def generate_insights(self) -> List[str]:
        \"\"\"Generate actionable insights\"\"\"
        # TODO: Add insight generation
        return []

def main():
    \"\"\"Main analysis workflow\"\"\"
    # TODO: Update with actual data path
    analyzer = DataAnalyzer("data.csv")
    
    if not analyzer.load_data():
        return
    
    # Step 1: Explore data
    exploration = analyzer.explore_data()
    print("Data Exploration:")
    print(json.dumps(exploration, indent=2))
    
    # Step 2: Clean data
    if not analyzer.clean_data():
        return
    
    # Step 3: Analyze patterns
    patterns = analyzer.analyze_patterns()
    
    # Step 4: Create visualizations
    viz_files = analyzer.create_visualizations()
    
    # Step 5: Generate insights
    insights = analyzer.generate_insights()
    
    print(f"Analysis complete. Visualizations: {viz_files}")
    print(f"Insights: {insights}")

if __name__ == "__main__":
    main()
                """,
                resources=["Pandas", "NumPy", "Matplotlib", "Seaborn", "Statistical analysis"],
                success_criteria=["Clean data", "Meaningful visualizations", "Actionable insights", "Reproducible analysis"],
                common_pitfalls=["Data quality issues", "Incorrect statistical methods", "Misleading visualizations", "Invalid conclusions"]
            ),
            
            # Debug Templates
            "debug_fix": SolutionTemplate(
                template_id="debug_fix",
                task_type=TaskType.DEBUG,
                difficulty=DifficultyLevel.INTERMEDIATE,
                approach="Systematic debugging with root cause analysis",
                steps=[
                    "1. Reproduce the error",
                    "2. Analyze error messages and stack traces",
                    "3. Identify potential root causes",
                    "4. Create minimal reproduction case",
                    "5. Test hypotheses",
                    "6. Implement fix",
                    "7. Verify solution"
                ],
                code_template="""
# Debug Solution for {task_title}
import logging
import traceback
from typing import Any, Dict, List

class DebugSolver:
    \"\"\"Systematic debugging approach\"\"\"
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.error_history = []
    
    def reproduce_error(self, context: Dict[str, Any]) -> bool:
        \"\"\"Attempt to reproduce the error\"\"\"
        try:
            # TODO: Add code to reproduce error
            result = self._run_problematic_code(context)
            return True  # Error reproduced
        except Exception as e:
            self.error_history.append({
                "timestamp": datetime.now().isoformat(),
                "error": str(e),
                "traceback": traceback.format_exc(),
                "context": context
            })
            return True
    
    def analyze_error(self) -> Dict[str, Any]:
        \"\"\"Analyze error patterns and root causes\"\"\"
        if not self.error_history:
            return {}
        
        latest_error = self.error_history[-1]
        
        # TODO: Add error analysis logic
        analysis = {
            "error_type": type(eval(latest_error["error"])).__name__ if latest_error["error"] else "Unknown",
            "error_message": latest_error["error"],
            "stack_trace": latest_error["traceback"],
            "potential_causes": [],
            "affected_components": []
        }
        
        return analysis
    
    def generate_hypotheses(self, error_analysis: Dict[str, Any]) -> List[str]:
        \"\"\"Generate potential root cause hypotheses\"\"\"
        # TODO: Add hypothesis generation logic
        return []
    
    def test_hypothesis(self, hypothesis: str, context: Dict[str, Any]) -> bool:
        \"\"\"Test a specific hypothesis\"\"\"
        # TODO: Add hypothesis testing logic
        return False
    
    def implement_fix(self, confirmed_cause: str) -> str:
        \"\"\"Implement fix for confirmed root cause\"\"\"
        # TODO: Add fix implementation logic
        return "# TODO: Implement fix based on confirmed cause"
    
    def verify_fix(self, fix_code: str, context: Dict[str, Any]) -> bool:
        \"\"\"Verify that the fix resolves the issue\"\"\"
        try:
            # TODO: Add fix verification logic
            return True
        except Exception as e:
            self.logger.error(f"Fix verification failed: {e}")
            return False

def main():
    \"\"\"Main debugging workflow\"\"\"
    solver = DebugSolver()
    
    # TODO: Update with actual context
    context = {}
    
    # Step 1: Reproduce error
    if solver.reproduce_error(context):
        print("Error successfully reproduced")
    
    # Step 2: Analyze error
    analysis = solver.analyze_error()
    print("Error Analysis:")
    print(json.dumps(analysis, indent=2))
    
    # Step 3: Generate hypotheses
    hypotheses = solver.generate_hypotheses(analysis)
    print(f"Hypotheses: {hypotheses}")
    
    # Step 4: Test hypotheses
    confirmed_cause = None
    for hypothesis in hypotheses:
        if solver.test_hypothesis(hypothesis, context):
            confirmed_cause = hypothesis
            break
    
    if confirmed_cause:
        print(f"Confirmed root cause: {confirmed_cause}")
        
        # Step 5: Implement fix
        fix_code = solver.implement_fix(confirmed_cause)
        print(f"Fix implemented: {fix_code}")
        
        # Step 6: Verify fix
        if solver.verify_fix(fix_code, context):
            print("Fix verified successfully!")
        else:
            print("Fix verification failed")
    else:
        print("Could not confirm root cause")

if __name__ == "__main__":
    main()
                """,
                resources=["Debugging techniques", "Error analysis", "Stack trace analysis", "Hypothesis testing"],
                success_criteria=["Error reproduced", "Root cause identified", "Fix implemented", "Solution verified"],
                common_pitfalls=["Incomplete error reproduction", "Incorrect root cause analysis", "Incomplete fix", "Insufficient testing"]
            )
        }
        
        logger.info(f"✅ Loaded {len(templates)} solution templates")
        return templates
    
    def _initialize_pattern_recognition(self) -> Dict[str, Any]:
        """Initialisiere Pattern-Erkennung für Aufgaben"""
        
        patterns = {
            "task_indicators": [
                "write", "implement", "create", "build", "develop", "code",
                "analyze", "debug", "fix", "optimize", "improve",
                "design", "plan", "document", "test", "validate"
            ],
            
            "difficulty_keywords": {
                "beginner": ["basic", "simple", "introductory", "fundamental", "elementary"],
                "intermediate": ["moderate", "intermediate", "standard", "regular"],
                "advanced": ["advanced", "complex", "sophisticated", "challenging"],
                "expert": ["expert", "master", "professional", "production-grade"]
            },
            
            "technology_keywords": {
                "python": ["python", ".py", "def ", "import ", "class "],
                "javascript": ["javascript", "js", ".js", "function", "const ", "let "],
                "html": ["html", ".html", "<div", "<p>", "<h"],
                "css": ["css", ".css", "style", "color", "margin", "padding"],
                "sql": ["sql", "select", "insert", "update", "delete", "database"],
                "data_analysis": ["analyze", "dataset", "csv", "pandas", "numpy"]
            },
            
            "output_requirements": [
                "function", "class", "script", "program", "application",
                "report", "analysis", "visualization", "dashboard",
                "api", "endpoint", "service", "module"
            ]
        }
        
        logger.info("✅ Pattern recognition initialized")
        return patterns
    
    def extract_task_from_lesson(self, lesson_content: str, lesson_title: str = "") -> Optional[TaskSpecification]:
        """Extrahiere Aufgaben-Spezifikation aus Lektions-Inhalt"""
        
        logger.info(f"🔍 Extracting task from lesson: {lesson_title[:50]}...")
        
        try:
            # 1. Finde Task-Anweisungen
            task_instructions = self._find_task_instructions(lesson_content)
            
            if not task_instructions:
                logger.warning("No clear task instructions found")
                return None
            
            # 2. Analysiere Anforderungen
            requirements = self._extract_requirements(task_instructions)
            
            # 3. Identifiziere Constraints
            constraints = self._extract_constraints(task_instructions)
            
            # 4. Bestimme Task-Typ
            task_type = self._classify_task_type(task_instructions)
            
            # 5. Schätze Schwierigkeit
            difficulty = self._estimate_difficulty(task_instructions, requirements)
            
            # 6. Extrahiere erwartete Ausgabe
            expected_output = self._extract_expected_output(task_instructions)
            
            # 7. Identifiziere benötigte Ressourcen
            resources = self._identify_resources(task_instructions)
            
            # 8. Finde Beispiele
            examples = self._extract_examples(task_instructions)
            
            # 9. Schätze Zeitbedarf
            time_estimate = self._estimate_time(task_type, difficulty, len(requirements))
            
            task_spec = TaskSpecification(
                task_id=f"task_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                title=lesson_title or f"Task from {datetime.now().strftime('%Y-%m-%d')}",
                description=task_instructions,
                task_type=task_type,
                difficulty=difficulty,
                requirements=requirements,
                constraints=constraints,
                expected_output=expected_output,
                context={
                    "lesson_title": lesson_title,
                    "extraction_timestamp": datetime.now().isoformat(),
                    "confidence": self._calculate_extraction_confidence(task_instructions)
                },
                time_estimate=time_estimate,
                resources=resources,
                examples=examples
            )
            
            logger.info(f"✅ Task extracted: {task_spec.task_type.value} - {task_spec.difficulty.value}")
            return task_spec
            
        except Exception as e:
            logger.error(f"❌ Task extraction failed: {e}")
            return None
    
    def _find_task_instructions(self, content: str) -> str:
        """Finde die eigentlichen Task-Anweisungen im Content"""
        
        # Suche nach Task-Indikatoren
        task_patterns = [
            r'(?:task|assignment|exercise|activity)[:\s]*[^.]*[.!?](.*?)(?=\n\n|\n[A-Z]|\Z)',
            r'(?:please|you should|your task is)[^:]*[:\s]*([^.]*)[.!?]',
            r'(?:write|implement|create|build|develop)[^.]*[.!?]\s*(.*?)(?=\n\n|\n[A-Z]|\Z)',
            r'(?:analyze|debug|fix|optimize)[^.]*[.!?]\s*(.*?)(?=\n\n|\n[A-Z]|\Z)'
        ]
        
        for pattern in task_patterns:
            match = re.search(pattern, content, re.IGNORECASE | re.DOTALL)
            if match:
                task_text = match.group(1) if match.groups() else match.group(0)
                return self._clean_task_text(task_text)
        
        # Fallback: Finde längsten Absatz mit Task-Keywords
        paragraphs = content.split('\n\n')
        task_paragraphs = []
        
        for paragraph in paragraphs:
            if any(keyword in paragraph.lower() for keyword in self.pattern_recognition["task_indicators"]):
                task_paragraphs.append(paragraph)
        
        if task_paragraphs:
            return self._clean_task_text(max(task_paragraphs, key=len))
        
        return ""
    
    def _clean_task_text(self, text: str) -> str:
        """Bereinige Task-Text von unnötigen Elementen"""
        
        # Entferne überflüssige Whitespaces
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Entferne Markdown-Formatierung
        text = re.sub(r'[#*`_]', '', text)
        
        # Entferne HTML-Tags (einfach)
        text = re.sub(r'<[^>]+>', '', text)
        
        return text
    
    def _extract_requirements(self, task_text: str) -> List[str]:
        """Extrahiere spezifische Anforderungen aus dem Task-Text"""
        
        requirements = []
        
        # Suche nach Requirement-Patterns
        requirement_patterns = [
            r'(?:requirement|must|should|need to)[^:]*[:\s]*([^.]*)',
            r'(?:function|method|class|variable)[^.]*[.!?]\s*(.*?)(?=\n|$)',
            r'(?:include|contain|have)[^.]*[.!?]\s*(.*?)(?=\n|$)'
        ]
        
        for pattern in requirement_patterns:
            matches = re.findall(pattern, task_text, re.IGNORECASE)
            for match in matches:
                cleaned_req = self._clean_task_text(match)
                if len(cleaned_req) > 5:  # Mindestlänge
                    requirements.append(cleaned_req)
        
        return list(set(requirements))  # Entferne Duplikate
    
    def _extract_constraints(self, task_text: str) -> List[str]:
        """Extrahiere Constraints und Einschränkungen"""
        
        constraints = []
        
        # Constraint-Keywords
        constraint_patterns = [
            r'(?:constraint|limitation|restriction)[^:]*[:\s]*([^.]*)',
            r'(?:without|no|not)[^.]*[.!?]\s*(.*?)(?=\n|$)',
            r'(?:only|just|simply)[^.]*[.!?]\s*(.*?)(?=\n|$)',
            r'(?:time|memory|complexity)[^.]*[.!?]\s*(.*?)(?=\n|$)'
        ]
        
        for pattern in constraint_patterns:
            matches = re.findall(pattern, task_text, re.IGNORECASE)
            for match in matches:
                cleaned_constraint = self._clean_task_text(match)
                if len(cleaned_constraint) > 3:
                    constraints.append(cleaned_constraint)
        
        return list(set(constraints))
    
    def _classify_task_type(self, task_text: str) -> TaskType:
        """Klassifiziere den Task-Typ basierend auf dem Text"""
        
        # Zähle Keywords für jeden Typ
        type_scores = {
            TaskType.CODING: 0,
            TaskType.ANALYSIS: 0,
            TaskType.DESIGN: 0,
            TaskType.DEBUG: 0,
            TaskType.IMPLEMENTATION: 0,
            TaskType.OPTIMIZATION: 0
        }
        
        # Coding Keywords
        coding_keywords = ["write", "code", "implement", "program", "function", "class", "script"]
        for keyword in coding_keywords:
            if keyword in task_text.lower():
                type_scores[TaskType.CODING] += 2
        
        # Analysis Keywords
        analysis_keywords = ["analyze", "examine", "investigate", "explore", "study", "review"]
        for keyword in analysis_keywords:
            if keyword in task_text.lower():
                type_scores[TaskType.ANALYSIS] += 2
        
        # Debug Keywords
        debug_keywords = ["debug", "fix", "error", "bug", "issue", "problem"]
        for keyword in debug_keywords:
            if keyword in task_text.lower():
                type_scores[TaskType.DEBUG] += 3
        
        # Design Keywords
        design_keywords = ["design", "plan", "architecture", "structure", "layout"]
        for keyword in design_keywords:
            if keyword in task_text.lower():
                type_scores[TaskType.DESIGN] += 2
        
        # Implementation Keywords
        impl_keywords = ["build", "create", "develop", "construct", "make"]
        for keyword in impl_keywords:
            if keyword in task_text.lower():
                type_scores[TaskType.IMPLEMENTATION] += 2
        
        # Optimization Keywords
        opt_keywords = ["optimize", "improve", "enhance", "performance", "efficiency"]
        for keyword in opt_keywords:
            if keyword in task_text.lower():
                type_scores[TaskType.OPTIMIZATION] += 2
        
        # Technologie-spezifische Keywords
        for tech, keywords in self.pattern_recognition["technology_keywords"].items():
            if any(keyword in task_text.lower() for keyword in keywords):
                if tech in ["python", "javascript", "html", "css"]:
                    type_scores[TaskType.CODING] += 1
                elif tech == "data_analysis":
                    type_scores[TaskType.ANALYSIS] += 1
        
        # Rücke den höchstbewerteten Typ
        return max(type_scores, key=type_scores.get)
    
    def _estimate_difficulty(self, task_text: str, requirements: List[str]) -> DifficultyLevel:
        """Schätze die Schwierigkeit des Tasks"""
        
        difficulty_scores = {
            DifficultyLevel.BEGINNER: 0,
            DifficultyLevel.INTERMEDIATE: 0,
            DifficultyLevel.ADVANCED: 0,
            DifficultyLevel.EXPERT: 0
        }
        
        # Keywords für Schwierigkeit
        for difficulty, keywords in self.pattern_recognition["difficulty_keywords"].items():
            for keyword in keywords:
                if keyword in task_text.lower():
                    if difficulty == "beginner":
                        difficulty_scores[DifficultyLevel.BEGINNER] += 3
                    elif difficulty == "intermediate":
                        difficulty_scores[DifficultyLevel.INTERMEDIATE] += 3
                    elif difficulty == "advanced":
                        difficulty_scores[DifficultyLevel.ADVANCED] += 3
                    elif difficulty == "expert":
                        difficulty_scores[DifficultyLevel.EXPERT] += 3
        
        # Anzahl der Anforderungen
        req_count = len(requirements)
        if req_count <= 2:
            difficulty_scores[DifficultyLevel.BEGINNER] += 2
        elif req_count <= 4:
            difficulty_scores[DifficultyLevel.INTERMEDIATE] += 2
        elif req_count <= 6:
            difficulty_scores[DifficultyLevel.ADVANCED] += 2
        else:
            difficulty_scores[DifficultyLevel.EXPERT] += 2
        
        # Komplexitätsindikatoren
        complexity_indicators = ["multiple", "several", "complex", "advanced", "sophisticated"]
        for indicator in complexity_indicators:
            if indicator in task_text.lower():
                difficulty_scores[DifficultyLevel.ADVANCED] += 1
                difficulty_scores[DifficultyLevel.EXPERT] += 1
        
        return max(difficulty_scores, key=difficulty_scores.get)
    
    def _extract_expected_output(self, task_text: str) -> str:
        """Extrahiere die erwartete Ausgabe"""
        
        output_patterns = [
            r'(?:output|result|return|produce)[^:]*[:\s]*([^.]*)',
            r'(?:should|must|will)[^.]*[.!?]\s*(.*?)(?:return|output|produce)',
            r'(?:function|method|class)[^.]*[.!?]\s*(.*?)(?:that|which)[^.]*[.!?]\s*(.*?)(?:returns|outputs|produces)'
        ]
        
        for pattern in output_patterns:
            match = re.search(pattern, task_text, re.IGNORECASE)
            if match:
                output_text = match.group(1) if match.groups() else match.group(0)
                return self._clean_task_text(output_text)
        
        # Fallback: Suche nach Output-Keywords
        for keyword in self.pattern_recognition["output_requirements"]:
            if keyword in task_text.lower():
                # Finde Satz mit Keyword
                sentences = task_text.split('.')
                for sentence in sentences:
                    if keyword in sentence.lower():
                        return self._clean_task_text(sentence)
        
        return "Complete solution as specified"
    
    def _identify_resources(self, task_text: str) -> List[str]:
        """Identifiziere benötigte Ressourcen und Tools"""
        
        resources = []
        
        # Technologie-spezifische Ressourcen
        for tech, keywords in self.pattern_recognition["technology_keywords"].items():
            if any(keyword in task_text.lower() for keyword in keywords):
                if tech == "python":
                    resources.extend(["Python", "Standard Library", "IDE"])
                elif tech == "javascript":
                    resources.extend(["JavaScript", "Node.js", "Browser Console"])
                elif tech == "html":
                    resources.extend(["HTML", "Web Browser", "HTML Validator"])
                elif tech == "css":
                    resources.extend(["CSS", "Style Guide", "Browser DevTools"])
                elif tech == "sql":
                    resources.extend(["SQL", "Database", "SQL Client"])
                elif tech == "data_analysis":
                    resources.extend(["Pandas", "NumPy", "Matplotlib", "Jupyter Notebook"])
        
        # Allgemeine Ressourcen
        if any(word in task_text.lower() for word in ["test", "testing"]):
            resources.append("Testing Framework")
        
        if any(word in task_text.lower() for word in ["document", "documentation"]):
            resources.append("Documentation Tools")
        
        if any(word in task_text.lower() for word in ["api", "endpoint"]):
            resources.append("API Documentation")
        
        return list(set(resources))
    
    def _extract_examples(self, task_text: str) -> List[Dict[str, Any]]:
        """Extrahiere Beispiele aus dem Task-Text"""
        
        examples = []
        
        # Suche nach Beispielen
        example_patterns = [
            r'(?:example|for instance|such as)[^:]*[:\s]*([^.]*)',
            r'(?:e\.g\.|eg)[^.]*[.!?]\s*(.*?)(?=\n\n|\n[A-Z]|\Z)',
            r'```([^`]*)```',
            r'`([^`]*)`'
        ]
        
        for pattern in example_patterns:
            matches = re.findall(pattern, task_text, re.IGNORECASE | re.DOTALL)
            for match in matches:
                example = {
                    "description": self._clean_task_text(match),
                    "type": "code" if pattern.startswith('```') else "text"
                }
                examples.append(example)
        
        return examples[:3]  # Top 3 Beispiele
    
    def _estimate_time(self, task_type: TaskType, difficulty: DifficultyLevel, requirement_count: int) -> int:
        """Schätze Zeitbedarf in Minuten"""
        
        # Basis-Zeiten nach Typ und Schwierigkeit
        base_times = {
            (TaskType.CODING, DifficultyLevel.BEGINNER): 30,
            (TaskType.CODING, DifficultyLevel.INTERMEDIATE): 60,
            (TaskType.CODING, DifficultyLevel.ADVANCED): 120,
            (TaskType.CODING, DifficultyLevel.EXPERT): 180,
            
            (TaskType.ANALYSIS, DifficultyLevel.BEGINNER): 20,
            (TaskType.ANALYSIS, DifficultyLevel.INTERMEDIATE): 45,
            (TaskType.ANALYSIS, DifficultyLevel.ADVANCED): 90,
            (TaskType.ANALYSIS, DifficultyLevel.EXPERT): 150,
            
            (TaskType.DEBUG, DifficultyLevel.BEGINNER): 25,
            (TaskType.DEBUG, DifficultyLevel.INTERMEDIATE): 50,
            (TaskType.DEBUG, DifficultyLevel.ADVANCED): 100,
            (TaskType.DEBUG, DifficultyLevel.EXPERT): 160,
            
            (TaskType.DESIGN, DifficultyLevel.BEGINNER): 25,
            (TaskType.DESIGN, DifficultyLevel.INTERMEDIATE): 50,
            (TaskType.DESIGN, DifficultyLevel.ADVANCED): 100,
            (TaskType.DESIGN, DifficultyLevel.EXPERT): 140,
            
            (TaskType.IMPLEMENTATION, DifficultyLevel.BEGINNER): 35,
            (TaskType.IMPLEMENTATION, DifficultyLevel.INTERMEDIATE): 70,
            (TaskType.IMPLEMENTATION, DifficultyLevel.ADVANCED): 140,
            (TaskType.IMPLEMENTATION, DifficultyLevel.EXPERT): 200,
            
            (TaskType.OPTIMIZATION, DifficultyLevel.BEGINNER): 40,
            (TaskType.OPTIMIZATION, DifficultyLevel.INTERMEDIATE): 80,
            (TaskType.OPTIMIZATION, DifficultyLevel.ADVANCED): 160,
            (TaskType.OPTIMIZATION, DifficultyLevel.EXPERT): 240
        }
        
        base_time = base_times.get((task_type, difficulty), 60)
        
        # Anpassung nach Anzahl der Anforderungen
        requirement_factor = 1.0 + (requirement_count - 1) * 0.2
        
        return int(base_time * requirement_factor)
    
    def _calculate_extraction_confidence(self, task_text: str) -> float:
        """Berechne Vertrauen in die Extraktion"""
        
        confidence = 0.5  # Basis-Vertrauen
        
        # Task-Klarheit
        if any(keyword in task_text.lower() for keyword in self.pattern_recognition["task_indicators"]):
            confidence += 0.2
        
        # Anforderungen vorhanden
        if len(self._extract_requirements(task_text)) > 0:
            confidence += 0.1
        
        # Erwartete Ausgabe klar
        if self._extract_expected_output(task_text) != "Complete solution as specified":
            confidence += 0.1
        
        # Beispiele vorhanden
        if len(self._extract_examples(task_text)) > 0:
            confidence += 0.1
        
        return min(confidence, 1.0)
    
    def generate_solution_approach(self, task_spec: TaskSpecification) -> Dict[str, Any]:
        """Generiere Lösungsansatz basierend auf Task-Spezifikation"""
        
        logger.info(f"🎯 Generating solution approach for: {task_spec.title}")
        
        # Wähle passendes Template
        template_key = self._select_template(task_spec.task_type, task_spec.difficulty)
        template = self.task_templates.get(template_key)
        
        if not template:
            logger.warning(f"No template found for {template_key}")
            return {"error": "No suitable template available"}
        
        # Personalisiere Template
        approach = {
            "task_id": task_spec.task_id,
            "template_used": template_key,
            "approach_description": template.approach,
            "steps": template.steps,
            "personalized_code": self._personalize_code_template(template.code_template, task_spec),
            "resources": template.resources + task_spec.resources,
            "success_criteria": template.success_criteria,
            "common_pitfalls": template.common_pitfalls,
            "estimated_time": task_spec.time_estimate,
            "confidence": self._calculate_solution_confidence(task_spec, template),
            "next_steps": self._generate_next_steps(task_spec, template)
        }
        
        logger.info(f"✅ Solution approach generated with confidence: {approach['confidence']:.2f}")
        return approach
    
    def _select_template(self, task_type: TaskType, difficulty: DifficultyLevel) -> str:
        """Wähle das passendste Template"""
        
        template_mapping = {
            (TaskType.CODING, DifficultyLevel.BEGINNER): "python_beginner",
            (TaskType.CODING, DifficultyLevel.INTERMEDIATE): "python_intermediate",
            (TaskType.CODING, DifficultyLevel.ADVANCED): "python_intermediate",
            (TaskType.CODING, DifficultyLevel.EXPERT): "python_intermediate",
            
            (TaskType.ANALYSIS, DifficultyLevel.BEGINNER): "data_analysis",
            (TaskType.ANALYSIS, DifficultyLevel.INTERMEDIATE): "data_analysis",
            (TaskType.ANALYSIS, DifficultyLevel.ADVANCED): "data_analysis",
            (TaskType.ANALYSIS, DifficultyLevel.EXPERT): "data_analysis",
            
            (TaskType.DEBUG, DifficultyLevel.BEGINNER): "debug_fix",
            (TaskType.DEBUG, DifficultyLevel.INTERMEDIATE): "debug_fix",
            (TaskType.DEBUG, DifficultyLevel.ADVANCED): "debug_fix",
            (TaskType.DEBUG, DifficultyLevel.EXPERT): "debug_fix",
            
            # Fallback für andere Typen
            (TaskType.DESIGN, DifficultyLevel.BEGINNER): "python_beginner",
            (TaskType.IMPLEMENTATION, DifficultyLevel.BEGINNER): "python_beginner",
            (TaskType.OPTIMIZATION, DifficultyLevel.BEGINNER): "python_intermediate"
        }
        
        return template_mapping.get((task_type, difficulty), "python_beginner")
    
    def _personalize_code_template(self, template: str, task_spec: TaskSpecification) -> str:
        """Personalisiere Code-Template mit Task-spezifischen Details"""
        
        if not template:
            return ""
        
        # Ersetze Platzhalter
        personalized = template.format(
            task_title=task_spec.title,
            task_description=task_spec.description
        )
        
        # Füge Anforderungen als Kommentare hinzu
        requirements_comment = "# Requirements:\n"
        for i, req in enumerate(task_spec.requirements, 1):
            requirements_comment += f"# {i}. {req}\n"
        
        # Füge Constraints als Kommentare hinzu
        constraints_comment = "# Constraints:\n"
        for i, constraint in enumerate(task_spec.constraints, 1):
            constraints_comment += f"# {i}. {constraint}\n"
        
        # Baue alles zusammen
        final_code = f"{requirements_comment}\n{constraints_comment}\n{personalized}"
        
        return final_code
    
    def _calculate_solution_confidence(self, task_spec: TaskSpecification, template: SolutionTemplate) -> float:
        """Berechne Vertrauen in die generierte Lösung"""
        
        confidence = 0.7  # Basis-Vertrauen
        
        # Task-Typ passt zu Template-Typ
        if task_spec.task_type == template.task_type:
            confidence += 0.1
        
        # Schwierigkeit passt
        if task_spec.difficulty == template.difficulty:
            confidence += 0.1
        
        # Anforderungen sind gut definiert
        if len(task_spec.requirements) >= 2:
            confidence += 0.05
        
        # Task-Extraktions-Vertrauen
        confidence += task_spec.context.get("confidence", 0) * 0.05
        
        return min(confidence, 1.0)
    
    def _generate_next_steps(self, task_spec: TaskSpecification, template: SolutionTemplate) -> List[str]:
        """Generiere nächste Schritte für den Master Sommelier"""
        
        next_steps = [
            f"1. Review the generated solution approach and code template",
            f"2. Understand the requirements: {', '.join(task_spec.requirements[:3])}",
            f"3. Implement the solution following the {len(template.steps)} steps",
            f"4. Test against the success criteria",
            f"5. Avoid common pitfalls: {', '.join(template.common_pitfalls[:2])}"
        ]
        
        if task_spec.examples:
            next_steps.append(f"6. Study the provided examples for guidance")
        
        return next_steps
    
    def save_task_preparation(self, task_spec: TaskSpecification, solution_approach: Dict[str, Any]) -> str:
        """Speichere Task-Vorbereitung"""
        
        filename = f"task_preparation_{task_spec.task_id}.json"
        
        preparation_data = {
            "timestamp": datetime.now().isoformat(),
            "task_specification": {
                "task_id": task_spec.task_id,
                "title": task_spec.title,
                "description": task_spec.description,
                "task_type": task_spec.task_type.value,
                "difficulty": task_spec.difficulty.value,
                "requirements": task_spec.requirements,
                "constraints": task_spec.constraints,
                "expected_output": task_spec.expected_output,
                "time_estimate": task_spec.time_estimate,
                "resources": task_spec.resources,
                "examples": task_spec.examples
            },
            "solution_approach": solution_approach,
            "metadata": {
                "extraction_confidence": task_spec.context.get("confidence", 0),
                "solution_confidence": solution_approach.get("confidence", 0),
                "total_preparation_time": task_spec.time_estimate
            }
        }
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(preparation_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"✅ Task preparation saved: {filename}")
            return filename
            
        except Exception as e:
            logger.error(f"❌ Failed to save task preparation: {e}")
            return None

# Convenience Functions
def demo_task_preparation():
    """Demo der Task-Vorbereitung"""
    
    preparer = TaskPreparationSystem()
    
    # Beispiel-Lektionsinhalt
    sample_lesson = """
    Python Programming Exercise
    
    Your task is to write a Python function that calculates the factorial of a number.
    
    Requirements:
    - The function should be named 'factorial'
    - It should accept one integer parameter
    - It should handle edge cases like 0! = 1
    - Include proper error handling for negative numbers
    
    Constraints:
    - Do not use the math.factorial built-in function
    - Use recursion or iteration as you prefer
    
    Example:
    factorial(5) should return 120
    """
    
    # Task extrahieren
    task_spec = preparer.extract_task_from_lesson(sample_lesson, "Factorial Function Exercise")
    
    if task_spec:
        print("✅ Task extracted successfully:")
        print(f"   Type: {task_spec.task_type.value}")
        print(f"   Difficulty: {task_spec.difficulty.value}")
        print(f"   Requirements: {len(task_spec.requirements)}")
        print(f"   Time Estimate: {task_spec.time_estimate} minutes")
        
        # Lösungsansatz generieren
        solution_approach = preparer.generate_solution_approach(task_spec)
        
        if "error" not in solution_approach:
            print("\n✅ Solution approach generated:")
            print(f"   Template: {solution_approach['template_used']}")
            print(f"   Confidence: {solution_approach['confidence']:.2f}")
            print(f"   Steps: {len(solution_approach['steps'])}")
            
            # Speichern
            filename = preparer.save_task_preparation(task_spec, solution_approach)
            print(f"\n✅ Saved to: {filename}")
        else:
            print(f"❌ Solution approach failed: {solution_approach['error']}")
    else:
        print("❌ Task extraction failed")

if __name__ == "__main__":
    demo_task_preparation()
