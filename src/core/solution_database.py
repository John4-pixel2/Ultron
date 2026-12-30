#!/usr/bin/env python3
"""
Solution Database - Persistent Knowledge Retention System
Stores and retrieves solutions to avoid re-solving problems
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from enum import Enum


class SolutionStatus(Enum):
    """Status of a solution"""
    PROPOSED = "proposed"
    TESTING = "testing"
    VERIFIED = "verified"
    FAILED = "failed"
    DEPRECATED = "deprecated"


class ProblemType(Enum):
    """Types of problems"""
    LOGIN = "login"
    SESSION = "session"
    API = "api"
    CONFIGURATION = "configuration"
    DEPLOYMENT = "deployment"
    INTEGRATION = "integration"
    PERFORMANCE = "performance"
    SECURITY = "security"
    UI_UX = "ui_ux"
    GENERAL = "general"


@dataclass
class Problem:
    """Problem definition"""
    title: str
    description: str
    problem_type: ProblemType
    context: Dict[str, Any]
    symptoms: List[str]
    error_messages: List[str]
    created_at: datetime
    
    def to_hash(self) -> str:
        """Generate unique hash for problem"""
        content = f"{self.title}|{self.description}|{self.problem_type.value}"
        return hashlib.md5(content.encode()).hexdigest()


@dataclass
class Solution:
    """Solution definition"""
    problem_hash: str
    title: str
    description: str
    implementation: Dict[str, Any]
    code_snippets: List[str]
    files_modified: List[str]
    dependencies: List[str]
    success_rate: float
    test_results: List[Dict[str, Any]]
    status: SolutionStatus
    created_at: datetime
    last_updated: datetime
    verified_by: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['problem_type'] = self.problem_type.value if hasattr(self, 'problem_type') else None
        data['status'] = self.status.value
        data['created_at'] = self.created_at.isoformat()
        data['last_updated'] = self.last_updated.isoformat()
        return data


class SolutionDatabase:
    """Persistent solution database"""
    
    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or Path(__file__).parent.parent.parent
        self.db_file = self.project_root / ".solution_database.json"
        self.patterns_file = self.project_root / ".solution_patterns.json"
        
        self._solutions: Dict[str, Solution] = {}
        self._problems: Dict[str, Problem] = {}
        self._patterns: Dict[str, List[str]] = {}
        
        self._load_database()
    
    def _load_database(self) -> None:
        """Load solution database from disk"""
        try:
            if self.db_file.exists():
                with open(self.db_file, 'r') as f:
                    data = json.load(f)
                    
                # Load solutions
                for sol_data in data.get('solutions', []):
                    solution = self._dict_to_solution(sol_data)
                    self._solutions[solution.problem_hash] = solution
                
                # Load problems
                for prob_data in data.get('problems', []):
                    problem = self._dict_to_problem(prob_data)
                    self._problems[problem.to_hash()] = problem
                
                print(f"Loaded {len(self._solutions)} solutions and {len(self._problems)} problems")
            
            # Load patterns
            if self.patterns_file.exists():
                with open(self.patterns_file, 'r') as f:
                    self._patterns = json.load(f)
                    
        except Exception as e:
            print(f"Error loading solution database: {e}")
    
    def _save_database(self) -> None:
        """Save solution database to disk"""
        try:
            data = {
                'solutions': [sol.to_dict() for sol in self._solutions.values()],
                'problems': [self._problem_to_dict(prob) for prob in self._problems.values()],
                'last_updated': datetime.now().isoformat(),
                'version': '1.0'
            }
            
            with open(self.db_file, 'w') as f:
                json.dump(data, f, indent=2)
                
            # Save patterns
            with open(self.patterns_file, 'w') as f:
                json.dump(self._patterns, f, indent=2)
                
            print(f"Saved {len(self._solutions)} solutions to database")
            
        except Exception as e:
            print(f"Error saving solution database: {e}")
    
    def _dict_to_solution(self, data: Dict[str, Any]) -> Solution:
        """Convert dictionary to Solution"""
        return Solution(
            problem_hash=data['problem_hash'],
            title=data['title'],
            description=data['description'],
            implementation=data['implementation'],
            code_snippets=data['code_snippets'],
            files_modified=data['files_modified'],
            dependencies=data['dependencies'],
            success_rate=data['success_rate'],
            test_results=data['test_results'],
            status=SolutionStatus(data['status']),
            created_at=datetime.fromisoformat(data['created_at']),
            last_updated=datetime.fromisoformat(data['last_updated']),
            verified_by=data.get('verified_by')
        )
    
    def _dict_to_problem(self, data: Dict[str, Any]) -> Problem:
        """Convert dictionary to Problem"""
        return Problem(
            title=data['title'],
            description=data['description'],
            problem_type=ProblemType(data['problem_type']),
            context=data['context'],
            symptoms=data['symptoms'],
            error_messages=data['error_messages'],
            created_at=datetime.fromisoformat(data['created_at'])
        )
    
    def _problem_to_dict(self, problem: Problem) -> Dict[str, Any]:
        """Convert Problem to dictionary"""
        data = asdict(problem)
        data['problem_type'] = problem.problem_type.value
        data['created_at'] = problem.created_at.isoformat()
        return data
    
    def add_problem(self, problem: Problem) -> str:
        """Add a problem to the database"""
        problem_hash = problem.to_hash()
        self._problems[problem_hash] = problem
        self._save_database()
        return problem_hash
    
    def add_solution(self, solution: Solution) -> None:
        """Add a solution to the database"""
        self._solutions[solution.problem_hash] = solution
        self._save_database()
        
        # Update patterns
        self._update_patterns(solution)
    
    def find_solution(self, problem: Problem) -> Optional[Solution]:
        """Find existing solution for a problem"""
        problem_hash = problem.to_hash()
        
        # Exact match
        if problem_hash in self._solutions:
            solution = self._solutions[problem_hash]
            if solution.status == SolutionStatus.VERIFIED:
                return solution
        
        # Pattern matching
        return self._find_similar_solution(problem)
    
    def _find_similar_solution(self, problem: Problem) -> Optional[Solution]:
        """Find similar solution based on patterns"""
        for solution in self._solutions.values():
            if solution.status != SolutionStatus.VERIFIED:
                continue
            
            # Check problem type
            if problem.problem_type != solution.problem_type:
                continue
            
            # Check symptoms similarity
            symptom_match = len(set(problem.symptoms) & set(solution.symptoms.get('symptoms', [])))
            if symptom_match >= 2:  # At least 2 matching symptoms
                return solution
        
        return None
    
    def update_solution_status(self, problem_hash: str, status: SolutionStatus, 
                            test_results: Optional[List[Dict[str, Any]]] = None) -> None:
        """Update solution status"""
        if problem_hash in self._solutions:
            solution = self._solutions[problem_hash]
            solution.status = status
            solution.last_updated = datetime.now()
            
            if test_results:
                solution.test_results.extend(test_results)
                
            # Calculate success rate
            if solution.test_results:
                successful = sum(1 for tr in solution.test_results if tr.get('success', False))
                solution.success_rate = successful / len(solution.test_results)
            
            self._save_database()
    
    def _update_patterns(self, solution: Solution) -> None:
        """Update solution patterns"""
        problem_type = solution.problem_type.value
        
        if problem_type not in self._patterns:
            self._patterns[problem_type] = []
        
        # Add keywords from solution
        keywords = []
        keywords.extend(solution.title.lower().split())
        keywords.extend(solution.description.lower().split())
        
        for snippet in solution.code_snippets:
            keywords.extend(snippet.lower().split())
        
        # Add unique keywords
        for keyword in keywords:
            if len(keyword) > 3 and keyword not in self._patterns[problem_type]:
                self._patterns[problem_type].append(keyword)
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        total_solutions = len(self._solutions)
        verified_solutions = len([s for s in self._solutions.values() if s.status == SolutionStatus.VERIFIED])
        
        problem_type_counts = {}
        for solution in self._solutions.values():
            problem_type = solution.problem_type.value
            problem_type_counts[problem_type] = problem_type_counts.get(problem_type, 0) + 1
        
        return {
            'total_solutions': total_solutions,
            'verified_solutions': verified_solutions,
            'success_rate': verified_solutions / total_solutions if total_solutions > 0 else 0,
            'problem_types': problem_type_counts,
            'patterns_count': len(self._patterns),
            'last_updated': datetime.now().isoformat()
        }
    
    def search_solutions(self, query: str, problem_type: Optional[ProblemType] = None) -> List[Solution]:
        """Search solutions by query"""
        query_lower = query.lower()
        results = []
        
        for solution in self._solutions.values():
            if problem_type and solution.problem_type != problem_type:
                continue
            
            # Search in title and description
            if (query_lower in solution.title.lower() or 
                query_lower in solution.description.lower()):
                results.append(solution)
                continue
            
            # Search in code snippets
            for snippet in solution.code_snippets:
                if query_lower in snippet.lower():
                    results.append(solution)
                    break
        
        return results
    
    def get_recent_solutions(self, limit: int = 10) -> List[Solution]:
        """Get recent solutions"""
        sorted_solutions = sorted(
            self._solutions.values(),
            key=lambda x: x.created_at,
            reverse=True
        )
        return sorted_solutions[:limit]
    
    def export_knowledge_base(self) -> Dict[str, Any]:
        """Export knowledge base for AI training"""
        knowledge_base = {
            'solutions': [],
            'patterns': self._patterns,
            'export_timestamp': datetime.now().isoformat()
        }
        
        for solution in self._solutions.values():
            if solution.status == SolutionStatus.VERIFIED:
                knowledge_base['solutions'].append({
                    'problem_type': solution.problem_type.value,
                    'problem_description': solution.title,
                    'solution_description': solution.description,
                    'implementation': solution.implementation,
                    'code_snippets': solution.code_snippets,
                    'files_modified': solution.files_modified,
                    'success_rate': solution.success_rate,
                    'symptoms': solution.symptoms
                })
        
        return knowledge_base


def main():
    """Main execution function"""
    print("## SOLUTION DATABASE ##")
    print("=" * 50)
    
    db = SolutionDatabase()
    
    # Show statistics
    stats = db.get_statistics()
    print(f"Total Solutions: {stats['total_solutions']}")
    print(f"Verified Solutions: {stats['verified_solutions']}")
    print(f"Success Rate: {stats['success_rate']:.1%}")
    print(f"Problem Types: {list(stats['problem_types'].keys())}")
    print(f"Patterns: {stats['patterns_count']}")
    
    # Show recent solutions
    print("\n## RECENT SOLUTIONS ##")
    recent = db.get_recent_solutions(5)
    for solution in recent:
        print(f"- {solution.title} ({solution.status.value})")
    
    # Export knowledge base
    print("\n## KNOWLEDGE BASE EXPORT ##")
    knowledge_base = db.export_knowledge_base()
    print(f"Exported {len(knowledge_base['solutions'])} verified solutions")
    
    print("\nSolution database is ready for use!")


if __name__ == "__main__":
    main()
