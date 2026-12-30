"""
Repo Evaluation Agent - Bewertet externe GitHub-Repos auf Fit für dieses Projekt.

Pipeline:
  GitHub URL -> Metadata + README (GitHub API)
             -> Projekt-Kontext (config/agents.json, src/ai, unified_llm_client)
             -> Heuristik-Score + optional LLM-Analyse (GrokAPIClient)
             -> Fit-Score, Verdict, Integrations-Empfehlung
"""

import asyncio
import json
import logging
import re
import sys
import urllib.request
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

PROJECT_ROOT = Path(__file__).parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

try:
    from src.ai.grok_interface_clean import GrokAPIClient
except ImportError:
    GrokAPIClient = None

logger = logging.getLogger("RepoEvaluationAgent")

GITHUB_API = "https://api.github.com"


@dataclass
class RepoMetadata:
    owner: str
    name: str
    description: str = ""
    language: str = ""
    stars: int = 0
    forks: int = 0
    archived: bool = False
    pushed_at: str = ""
    license: str = ""
    topics: List[str] = field(default_factory=list)
    open_issues: int = 0


@dataclass
class EvaluationResult:
    repo_url: str
    metadata: RepoMetadata
    fit_score: int  # 0-100
    verdict: str  # "integrate" | "evaluate" | "skip"
    summary: str
    strengths: List[str]
    risks: List[str]
    integration_points: List[str]
    recommendation: str
    llm_analysis: Optional[Dict[str, Any]] = None
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "repo_url": self.repo_url,
            "metadata": self.metadata.__dict__,
            "fit_score": self.fit_score,
            "verdict": self.verdict,
            "summary": self.summary,
            "strengths": self.strengths,
            "risks": self.risks,
            "integration_points": self.integration_points,
            "recommendation": self.recommendation,
            "llm_analysis": self.llm_analysis,
            "timestamp": self.timestamp,
        }


class RepoEvaluationAgent:
    """Bewertet externe Repos gegen die Architektur dieses Projekts."""

    def __init__(self, project_root: Optional[Path] = None):
        self.project_root = project_root or PROJECT_ROOT
        self.client = GrokAPIClient() if GrokAPIClient else None
        self._project_context: Optional[str] = None

    # ------------------------------------------------------------------
    # GitHub fetching
    # ------------------------------------------------------------------

    @staticmethod
    def _parse_github_url(url: str) -> Optional[tuple]:
        m = re.match(r"https?://github\.com/([^/]+)/([^/]+?)(?:\.git)?/?$", url.strip())
        if m:
            return m.group(1), m.group(2)
        return None

    def _github_get(self, path: str) -> Optional[Dict[str, Any]]:
        req = urllib.request.Request(
            f"{GITHUB_API}{path}",
            headers={
                "Accept": "application/vnd.github+json",
                "User-Agent": "RepoEvaluationAgent/1.0",
            },
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return json.loads(resp.read().decode("utf-8"))
        except Exception as e:
            logger.warning(f"GitHub API fetch failed for {path}: {e}")
            return None

    def fetch_repo_data(self, url: str) -> Optional[tuple]:
        """Returns (RepoMetadata, readme_text) or None."""
        parsed = self._parse_github_url(url)
        if not parsed:
            return None
        owner, name = parsed

        data = self._github_get(f"/repos/{owner}/{name}")
        if not data:
            return None

        meta = RepoMetadata(
            owner=owner,
            name=name,
            description=data.get("description") or "",
            language=data.get("language") or "",
            stars=data.get("stargazers_count", 0),
            forks=data.get("forks_count", 0),
            archived=bool(data.get("archived")),
            pushed_at=data.get("pushed_at", ""),
            license=(data.get("license") or {}).get("spdx_id", ""),
            topics=data.get("topics") or [],
            open_issues=data.get("open_issues_count", 0),
        )

        readme = ""
        readme_data = self._github_get(f"/repos/{owner}/{name}/readme")
        if readme_data and readme_data.get("content"):
            import base64

            try:
                readme = base64.b64decode(readme_data["content"]).decode(
                    "utf-8", errors="ignore"
                )
            except Exception:
                readme = ""

        return meta, readme

    # ------------------------------------------------------------------
    # Project context
    # ------------------------------------------------------------------

    def _load_project_context(self) -> str:
        if self._project_context is not None:
            return self._project_context

        parts: List[str] = []

        agents_json = self.project_root / "config" / "agents.json"
        if agents_json.exists():
            try:
                agents = json.loads(agents_json.read_text())
                parts.append(f"Agent-Registry: {json.dumps(agents)[:2000]}")
            except Exception:
                pass

        ai_dir = self.project_root / "src" / "ai"
        if ai_dir.exists():
            modules = sorted(p.stem for p in ai_dir.glob("*.py"))[:60]
            parts.append(f"src/ai Module: {', '.join(modules)}")

        llm_client = self.project_root / "src" / "ai" / "unified_llm_client.py"
        if llm_client.exists():
            head = llm_client.read_text()[:3000]
            providers = re.findall(r'["\']([a-z_]+)["\']\s*:', head)
            parts.append(f"LLM-Provider (unified_llm_client): {sorted(set(providers))}")

        self._project_context = "\n".join(parts)[:6000]
        return self._project_context

    # ------------------------------------------------------------------
    # Heuristic scoring
    # ------------------------------------------------------------------

    def _heuristic_score(self, meta: RepoMetadata, readme: str) -> Dict[str, Any]:
        text = f"{meta.description} {readme[:4000]}".lower()
        topics = " ".join(meta.topics).lower()
        haystack = f"{text} {topics}"

        score = 50  # neutral baseline
        strengths: List[str] = []
        risks: List[str] = []
        integration_points: List[str] = []

        # Positive signals
        if meta.language == "Python":
            score += 10
            strengths.append("Python – passt direkt in den Stack")
        if meta.stars >= 1000:
            score += 10
            strengths.append(f"Hohe Adoption ({meta.stars} Stars)")
        elif meta.stars >= 100:
            score += 5
        if any(
            kw in haystack
            for kw in ["agent", "llm", "rag", "swarm", "orchestrat", "mcp"]
        ):
            score += 10
            strengths.append("Thematisch passend (AI/Agent-Ökosystem)")
            integration_points.append("src/ai/ – neuer Agent oder LLM-Client-Provider")
        if "fastapi" in haystack or "api" in haystack:
            integration_points.append("FastAPI-Endpoints in hotel/server.py oder neue API")
        if "streamlit" in haystack or "dashboard" in haystack:
            integration_points.append("Streamlit-Dashboard (pages/)")
        if any(kw in haystack for kw in ["supabase", "postgres", "database"]):
            integration_points.append("Supabase-Integration (src/core/supabase_client.py)")

        # Negative signals
        if meta.archived:
            score -= 25
            risks.append("Repository ist ARCHIVED – kein Maintenance mehr")
        days_stale = None
        if meta.pushed_at:
            try:
                pushed = datetime.fromisoformat(meta.pushed_at.replace("Z", "+00:00"))
                days_stale = (datetime.now(pushed.tzinfo) - pushed).days
                if days_stale > 365:
                    score -= 15
                    risks.append(f"Seit {days_stale} Tagen kein Update")
            except Exception:
                pass
        if any(
            kw in haystack
            for kw in ["gpu", "cuda", "pytorch", "training", "fine-tun", "vllm", "ollama"]
        ):
            score -= 10
            risks.append("Erfordert lokale GPU/Heavy-Inference – nicht kompatibel mit freellmapi-Provider-Stack")
            integration_points.append(
                "Nur als optionaler Self-Hosted-Endpoint (z.B. für unified_llm_client.py)"
            )
        if any(kw in haystack for kw in ["uncensor", "abliterat", "jailbreak", "refusal"]):
            risks.append("Ethik/Compliance-Risiko (Refusal-Suppression o.ä.) – juristisch prüfen")
        if meta.license in ("", "NOASSERTION", "Other"):
            risks.append(f"Unklare Lizenz ({meta.license or 'keine'}) – vor Nutzung klären")
        if meta.language and meta.language != "Python" and meta.language != "TypeScript":
            score -= 5
            risks.append(f"Sprache {meta.language} – Integrationsaufwand höher")

        score = max(0, min(100, score))

        if score >= 70:
            verdict = "integrate"
        elif score >= 45:
            verdict = "evaluate"
        else:
            verdict = "skip"

        return {
            "fit_score": score,
            "verdict": verdict,
            "strengths": strengths,
            "risks": risks,
            "integration_points": integration_points,
        }

    # ------------------------------------------------------------------
    # LLM analysis (optional)
    # ------------------------------------------------------------------

    def _llm_evaluate(self, meta: RepoMetadata, readme: str) -> Optional[Dict[str, Any]]:
        if not self.client:
            return None

        system_prompt = """
        Du bist ein Senior-Architect, der externe Open-Source-Repos auf Fit für ein
        bestehendes Projekt bewertet. Das Projekt ist ein "Master Sommelier" AI-Betriebssystem
        mit Swarm-Orchestrator, Banking-App-Integration, Supabase (RLS) und FreeLLM-API
        (externe LLM-Provider, KEIN Self-Hosting).

        Bewerte das Repo nach:
        1. fit_score (0-100): Wie nützlich ist es für DIESES Projekt?
        2. verdict: "integrate" | "evaluate" | "skip"
        3. summary: 2-3 Sätze auf Deutsch
        4. integration_points: konkrete Dateien/Module in diesem Projekt
        5. risks: technische, lizenzrechtliche, ethische Risiken

        Antworte NUR als JSON.
        """

        user_prompt = f"""
        Repo: {meta.owner}/{meta.name}
        Beschreibung: {meta.description}
        Sprache: {meta.language}, Stars: {meta.stars}, Archiviert: {meta.archived}
        Lizenz: {meta.license}, Topics: {meta.topics}

        Projekt-Kontext:
        {self._load_project_context()}

        README (Auszug):
        {readme[:5000]}
        """

        try:
            response = self.client.get_json_response(system_prompt, user_prompt)
            if response.get("success"):
                return response.get("content")
        except Exception as e:
            logger.warning(f"LLM evaluation failed: {e}")
        return None

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def evaluate(self, url: str) -> EvaluationResult:
        """Hauptmethode: Evaluiert eine GitHub-Repo-URL."""
        fetched = await asyncio.to_thread(self.fetch_repo_data, url)
        if not fetched:
            raise ValueError(f"Konnte Repo-Daten nicht laden für: {url}")

        meta, readme = fetched
        heur = self._heuristic_score(meta, readme)

        llm_analysis = None
        if self.client:
            llm_analysis = await asyncio.to_thread(self._llm_evaluate, meta, readme)

        # LLM-Score hat Vorrang, falls vorhanden und valide
        fit_score = heur["fit_score"]
        verdict = heur["verdict"]
        summary = ""
        risks = list(heur["risks"])
        integration_points = list(heur["integration_points"])
        strengths = list(heur["strengths"])

        if isinstance(llm_analysis, dict):
            try:
                fit_score = int(llm_analysis.get("fit_score", fit_score))
                verdict = llm_analysis.get("verdict", verdict)
                summary = llm_analysis.get("summary", "")
                risks = llm_analysis.get("risks", risks) or risks
                integration_points = (
                    llm_analysis.get("integration_points", integration_points)
                    or integration_points
                )
            except Exception:
                pass

        if not summary:
            summary = (
                f"{meta.name}: {meta.description or 'keine Beschreibung'}. "
                f"Fit-Score {fit_score}/100 → {verdict}."
            )

        recommendation_map = {
            "integrate": "Empfohlen: Integration evaluieren und umsetzen.",
            "evaluate": "Mit Vorsicht: Erst Machbarkeits-Check (Lizenz, Hardware, Architektur-Fit).",
            "skip": "Nicht empfohlen: Aufwand/Nutzen-Verhältnis zu schlecht oder zu riskant.",
        }

        return EvaluationResult(
            repo_url=url,
            metadata=meta,
            fit_score=fit_score,
            verdict=verdict,
            summary=summary,
            strengths=strengths,
            risks=risks,
            integration_points=integration_points,
            recommendation=recommendation_map.get(verdict, ""),
            llm_analysis=llm_analysis,
        )


async def main():
    agent = RepoEvaluationAgent()
    result = await agent.evaluate("https://github.com/p-e-w/heretic")
    print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    asyncio.run(main())
