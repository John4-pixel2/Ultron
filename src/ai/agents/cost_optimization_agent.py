"""
💰 Cost-Optimization Agent

Verfolgt und optimiert GitHub Actions Kosten.
Schätzt Build-Minuten und identifiziert Einsparpotenziale.
"""

import re
import json
import logging
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime

logger = logging.getLogger(__name__)


@dataclass
class CostEstimate:
    """Kostenschätzung für einen Workflow"""
    workflow_file: str
    estimated_minutes_per_run: float
    runs_per_month: int
    estimated_monthly_cost: float
    optimization_potential: str  # "high", "medium", "low"
    potential_savings_percent: float
    potential_savings_usd: float
    recommendations: List[str]


@dataclass
class WorkflowMetrics:
    """Metriken für einen Workflow"""
    job_count: int
    matrix_size: int  # 1 = no matrix
    has_caching: bool
    has_parallel_jobs: bool
    install_steps: int
    test_steps: int
    heavy_dependencies: List[str]


class CostOptimizationAgent:
    """
    Agent für GitHub Actions Kosten-Optimierung.
    
    Features:
    - Schätzt Build-Minuten pro Workflow
    - Berechnet monatliche Kosten
    - Identifiziert Einsparpotenziale
    - Vergleicht mit Best Practices
    """
    
    # GitHub Actions Pricing (Ubuntu, aktuell)
    PRICE_PER_MINUTE = 0.008  # $0.008 pro Minute (Linux)
    
    # Zeitfaktoren für verschiedene Schritte (in Minuten)
    STEP_ESTIMATES = {
        "checkout": 0.5,
        "setup_python": 1.0,
        "setup_node": 1.0,
        "pip_install": 2.0,  # ohne Cache
        "pip_install_cached": 0.5,  # mit Cache
        "npm_install": 2.0,
        "npm_install_cached": 0.5,
        "pytest": 3.0,
        "black": 1.0,
        "isort": 0.5,
        "flake8": 1.0,
        "mypy": 2.0,
        "coverage": 1.0,
        "docker_build": 5.0,
        "build": 3.0,
        "test": 3.0,
    }
    
    # Schwere Dependencies (erhöhen Install-Zeit)
    HEAVY_DEPENDENCIES = [
        "torch", "tensorflow", "transformers", "accelerate",
        "airllm", "numpy", "pandas", "scikit-learn"
    ]
    
    def __init__(self, project_root: Path):
        self.project_root = Path(project_root)
        self.workflows_dir = self.project_root / ".github" / "workflows"
        self.budget_file = self.project_root / "config" / "ci_cost_budget.json"
        
        self._ensure_budget_file()
    
    def _ensure_budget_file(self):
        """Stellt sicher, dass Budget-Datei existiert"""
        if not self.budget_file.exists():
            self.budget_file.parent.mkdir(parents=True, exist_ok=True)
            default_budget = {
                "monthly_budget_usd": 50.0,
                "alert_threshold_percent": 80,
                "workflows": {}
            }
            self.budget_file.write_text(json.dumps(default_budget, indent=2))
    
    def analyze_workflow(self, workflow_file: str) -> CostEstimate:
        """
        Analysiert Kosten eines Workflows.
        
        Args:
            workflow_file: Workflow-Dateiname
            
        Returns:
            Kostenschätzung
        """
        file_path = self.workflows_dir / workflow_file
        
        if not file_path.exists():
            raise FileNotFoundError(f"Workflow nicht gefunden: {file_path}")
        
        content = file_path.read_text()
        
        # Extrahiere Metriken
        metrics = self._extract_metrics(content)
        
        # Schätze Build-Zeit
        build_time = self._estimate_build_time(content, metrics)
        
        # Lade Budget-Info
        budget = self._load_budget()
        workflow_budget = budget.get("workflows", {}).get(workflow_file, {})
        
        # Schätze Runs pro Monat
        runs_per_month = workflow_budget.get("estimated_runs_per_month", 100)
        
        # Berechne Kosten
        monthly_minutes = build_time * runs_per_month
        monthly_cost = monthly_minutes * self.PRICE_PER_MINUTE
        
        # Identifiziere Einsparpotenzial
        optimization = self._calculate_optimization_potential(
            content, metrics, build_time, monthly_cost
        )
        
        return CostEstimate(
            workflow_file=workflow_file,
            estimated_minutes_per_run=round(build_time, 1),
            runs_per_month=runs_per_month,
            estimated_monthly_cost=round(monthly_cost, 2),
            optimization_potential=optimization["level"],
            potential_savings_percent=optimization["savings_percent"],
            potential_savings_usd=optimization["savings_usd"],
            recommendations=optimization["recommendations"]
        )
    
    def _extract_metrics(self, content: str) -> WorkflowMetrics:
        """Extrahiert Workflow-Metriken"""
        # Zähle Jobs
        job_count = len(re.findall(r"^\s+[\w-]+:\s*$", content))
        if job_count == 0:
            job_count = 1  # Default single job
        
        # Matrix-Größe
        matrix_match = re.search(r"matrix:\s*\n\s*python-version:\s*\[([^\]]+)\]", content)
        if matrix_match:
            versions = matrix_match.group(1).split(",")
            matrix_size = len(versions)
        else:
            matrix_size = 1
        
        # Caching check
        has_caching = "actions/cache" in content or "~/.cache" in content
        
        # Parallele Jobs
        has_parallel_jobs = job_count > 1 and "needs:" not in content
        
        # Install-Schritte
        install_steps = len(re.findall(r"- name:.*[Ii]nstall", content))
        
        # Test-Schritte
        test_steps = len(re.findall(r"- name:.*[Tt]est", content))
        
        # Schwere Dependencies
        heavy_deps = []
        for dep in self.HEAVY_DEPENDENCIES:
            if dep in content.lower():
                heavy_deps.append(dep)
        
        return WorkflowMetrics(
            job_count=job_count,
            matrix_size=matrix_size,
            has_caching=has_caching,
            has_parallel_jobs=has_parallel_jobs,
            install_steps=install_steps,
            test_steps=test_steps,
            heavy_dependencies=heavy_deps
        )
    
    def _estimate_build_time(self, content: str, metrics: WorkflowMetrics) -> float:
        """Schätzt Build-Zeit in Minuten"""
        total_time = 0.0
        
        # Checkout
        total_time += self.STEP_ESTIMATES["checkout"]
        
        # Setup
        if "actions/setup-python" in content:
            total_time += self.STEP_ESTIMATES["setup_python"]
        if "actions/setup-node" in content:
            total_time += self.STEP_ESTIMATES["setup_node"]
        
        # Install (mit oder ohne Cache)
        for _ in range(metrics.install_steps):
            if metrics.has_caching:
                total_time += self.STEP_ESTIMATES["pip_install_cached"]
            else:
                total_time += self.STEP_ESTIMATES["pip_install"]
        
        # Schwere Dependencies = mehr Zeit
        if metrics.heavy_dependencies:
            total_time += len(metrics.heavy_dependencies) * 0.5
        
        # Test-Schritte
        for _ in range(metrics.test_steps):
            total_time += self.STEP_ESTIMATES["pytest"]
        
        # Code-Quality Tools
        if "black" in content.lower():
            total_time += self.STEP_ESTIMATES["black"]
        if "isort" in content.lower():
            total_time += self.STEP_ESTIMATES["isort"]
        if "flake8" in content.lower():
            total_time += self.STEP_ESTIMATES["flake8"]
        if "mypy" in content.lower():
            total_time += self.STEP_ESTIMATES["mypy"]
        
        # Docker
        if "docker build" in content.lower():
            total_time += self.STEP_ESTIMATES["docker_build"]
        
        # Matrix-Multiplikation
        # Parallele Jobs laufen parallel, aber kosten trotzdem mehr Minuten
        if not metrics.has_parallel_jobs:
            total_time *= metrics.matrix_size
        
        return total_time
    
    def _calculate_optimization_potential(
        self, content: str, metrics: WorkflowMetrics, 
        build_time: float, monthly_cost: float
    ) -> Dict:
        """Berechnet Optimierungspotenzial"""
        recommendations = []
        savings_factors = []
        
        # Caching
        if not metrics.has_caching:
            recommendations.append("Füge pip/npm caching hinzu (40-70% schneller)")
            savings_factors.append(0.5)  # 50% schneller
        
        # Schwere Dependencies
        if len(metrics.heavy_dependencies) > 2:
            recommendations.append(
                f"Optimiere schwere Dependencies: {', '.join(metrics.heavy_dependencies[:3])}"
            )
            savings_factors.append(0.8)
        
        # Parallele Jobs
        if not metrics.has_parallel_jobs and metrics.job_count > 1:
            recommendations.append("Nutze parallele Jobs für schnellere Builds")
            savings_factors.append(0.7)
        
        # Matrix-Optimierung
        if metrics.matrix_size > 3:
            recommendations.append(
                f"Reduziere Matrix-Größe (aktuell: {metrics.matrix_size} Versionen)"
            )
            savings_factors.append(0.6)
        
        # Fail-fast
        if "fail-fast: false" not in content and metrics.matrix_size > 1:
            recommendations.append("Füge 'fail-fast: false' hinzu (spart Reruns)")
        
        # Berechne Gesamt-Savings
        if savings_factors:
            avg_savings = sum(savings_factors) / len(savings_factors)
            savings_percent = (1 - avg_savings) * 100
            savings_usd = monthly_cost * (1 - avg_savings)
        else:
            savings_percent = 0.0
            savings_usd = 0.0
        
        # Level bestimmen
        if savings_percent > 40:
            level = "high"
        elif savings_percent > 20:
            level = "medium"
        else:
            level = "low"
        
        return {
            "level": level,
            "savings_percent": round(savings_percent, 1),
            "savings_usd": round(savings_usd, 2),
            "recommendations": recommendations
        }
    
    def _load_budget(self) -> Dict:
        """Lädt Budget-Konfiguration"""
        if self.budget_file.exists():
            return json.loads(self.budget_file.read_text())
        return {"monthly_budget_usd": 50.0, "workflows": {}}
    
    def update_budget(self, workflow_file: str, runs_per_month: int):
        """Aktualisiert Budget-Schätzung"""
        budget = self._load_budget()
        
        if "workflows" not in budget:
            budget["workflows"] = {}
        
        budget["workflows"][workflow_file] = {
            "estimated_runs_per_month": runs_per_month,
            "last_updated": datetime.now().isoformat()
        }
        
        self.budget_file.write_text(json.dumps(budget, indent=2))
        logger.info(f"Budget aktualisiert für {workflow_file}: {runs_per_month} runs/Monat")
    
    def generate_cost_report(self, workflow_file: str) -> str:
        """Generiert Kostenschätzungs-Report"""
        try:
            estimate = self.analyze_workflow(workflow_file)
        except FileNotFoundError:
            return f"\n❌ Workflow nicht gefunden: {workflow_file}\n"
        
        budget = self._load_budget()
        monthly_budget = budget.get("monthly_budget_usd", 50.0)
        budget_usage = (estimate.estimated_monthly_cost / monthly_budget) * 100
        
        lines = [
            f"\n{'='*60}",
            f"💰 Cost Optimization Report: {workflow_file}",
            f"{'='*60}",
            f"",
            f"📊 Aktuelle Schätzung:",
            f"   Build-Zeit: {estimate.estimated_minutes_per_run} Minuten/Run",
            f"   Runs/Monat: {estimate.runs_per_month}",
            f"   Monatliche Minuten: {estimate.estimated_minutes_per_run * estimate.runs_per_month:.0f}",
            f"",
            f"💵 Kosten:",
            f"   Geschätzte Kosten/Monat: ${estimate.estimated_monthly_cost}",
            f"   Budget: ${monthly_budget}/Monat",
            f"   Budget-Nutzung: {budget_usage:.1f}%",
        ]
        
        # Budget-Alert
        if budget_usage > 100:
            lines.extend([
                f"",
                f"🚨 WARNUNG: Budget überschritten!",
            ])
        elif budget_usage > 80:
            lines.extend([
                f"",
                f"⚠️ ACHTUNG: Budget-Nutzung > 80%",
            ])
        
        # Einsparpotenzial
        lines.extend([
            f"",
            f"💡 Optimierungspotenzial: {estimate.optimization_potential.upper()}",
        ])
        
        if estimate.potential_savings_percent > 0:
            lines.extend([
                f"   Mögliche Einsparung: {estimate.potential_savings_percent}%",
                f"   Potenzielle Ersparnis: ${estimate.potential_savings_usd}/Monat",
                f"   Neue geschätzte Kosten: ${estimate.estimated_monthly_cost - estimate.potential_savings_usd}/Monat",
            ])
        
        if estimate.recommendations:
            lines.extend([
                f"",
                f"📝 Empfohlene Maßnahmen:",
            ])
            for i, rec in enumerate(estimate.recommendations, 1):
                lines.append(f"   {i}. {rec}")
        
        lines.extend([
            f"",
            f"{'='*60}",
        ])
        
        return "\n".join(lines)
    
    def analyze_all_workflows(self) -> List[CostEstimate]:
        """Analysiert alle Workflows"""
        estimates = []
        
        for workflow_file in self.workflows_dir.glob("*.yml"):
            try:
                estimate = self.analyze_workflow(workflow_file.name)
                estimates.append(estimate)
            except Exception as e:
                logger.error(f"Fehler bei {workflow_file.name}: {e}")
        
        return estimates
    
    def generate_dashboard_data(self) -> Dict:
        """Generiert Daten für ein Cost-Dashboard"""
        estimates = self.analyze_all_workflows()
        
        total_monthly_cost = sum(e.estimated_monthly_cost for e in estimates)
        total_potential_savings = sum(e.potential_savings_usd for e in estimates)
        
        budget = self._load_budget()
        monthly_budget = budget.get("monthly_budget_usd", 50.0)
        
        return {
            "total_monthly_cost": round(total_monthly_cost, 2),
            "monthly_budget": monthly_budget,
            "budget_usage_percent": round((total_monthly_cost / monthly_budget) * 100, 1),
            "potential_savings": round(total_potential_savings, 2),
            "optimized_cost": round(total_monthly_cost - total_potential_savings, 2),
            "workflow_count": len(estimates),
            "workflows": [asdict(e) for e in estimates],
            "generated_at": datetime.now().isoformat(),
        }


def analyze_costs(workflow_file: str, project_root: str = ".") -> CostEstimate:
    """
    Analysiert Kosten eines Workflows.
    
    Example:
        estimate = analyze_costs("tests.yml")
        print(f"Monthly cost: ${estimate.estimated_monthly_cost}")
    """
    agent = CostOptimizationAgent(Path(project_root))
    return agent.analyze_workflow(workflow_file)


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Cost Optimization Agent")
    parser.add_argument("workflow", help="Workflow file to analyze (or 'all' for all workflows)")
    parser.add_argument(
        "--project-root",
        default=".",
        help="Project root directory"
    )
    parser.add_argument(
        "--set-runs",
        type=int,
        help="Set estimated runs per month for budget calculation"
    )
    parser.add_argument(
        "--dashboard",
        action="store_true",
        help="Generate dashboard data for all workflows"
    )
    
    args = parser.parse_args()
    
    agent = CostOptimizationAgent(Path(args.project_root))
    
    if args.dashboard:
        data = agent.generate_dashboard_data()
        print(json.dumps(data, indent=2))
    elif args.workflow == "all":
        estimates = agent.analyze_all_workflows()
        total_cost = sum(e.estimated_monthly_cost for e in estimates)
        total_savings = sum(e.potential_savings_usd for e in estimates)
        
        print(f"\n{'='*60}")
        print(f"💰 Cost Analysis: All Workflows")
        print(f"{'='*60}")
        for e in estimates:
            print(f"\n{e.workflow_file}:")
            print(f"   Cost/Month: ${e.estimated_monthly_cost}")
            print(f"   Potential Savings: ${e.potential_savings_usd}")
        print(f"\nTotal Monthly Cost: ${total_cost:.2f}")
        print(f"Total Potential Savings: ${total_savings:.2f}")
        print(f"Optimized Cost: ${total_cost - total_savings:.2f}")
        print(f"{'='*60}")
    else:
        if args.set_runs:
            agent.update_budget(args.workflow, args.set_runs)
        
        report = agent.generate_cost_report(args.workflow)
        print(report)
