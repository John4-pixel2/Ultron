#!/usr/bin/env python3
"""
📊 Dashboard Validation & Vergleichssystem
Vergleicht Dashboard-Versionen mit Screenshots und Metriken
"""

import asyncio
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from datetime import datetime
import aiohttp


@dataclass
class DashboardVersion:
    """Repräsentiert eine Dashboard-Version"""
    dashboard_name: str
    version_id: str  # git commit hash oder timestamp
    screenshot_path: Optional[Path]
    metrics: Dict[str, float]  # load_time, render_time, etc.
    html_hash: str  # Hash des HTML für Vergleich
    timestamp: str


@dataclass
class ComparisonResult:
    """Ergebnis eines Versions-Vergleichs"""
    dashboard_name: str
    baseline_version: str
    current_version: str
    visual_diff_score: float  # 0.0 = identisch, 1.0 = komplett verschieden
    performance_delta: Dict[str, float]  # z.B. {"load_time": -0.2} = 20% schneller
    breaking_changes: List[str]
    recommendations: List[str]
    timestamp: str


class DashboardValidationSystem:
    """
    📊 Validierung und Versions-Vergleich für Dashboards
    
    Features:
    - Screenshot-Vergleich zwischen Versionen
    - Performance-Metrik Tracking
    - Breaking Change Detection
    - Automated rollback recommendations
    """
    
    def __init__(self, base_path: Path = None):
        self.base_path = base_path or Path(".knowledge/dashboard_validation")
        self.base_path.mkdir(parents=True, exist_ok=True)
        self.screenshots_path = self.base_path / "screenshots"
        self.screenshots_path.mkdir(exist_ok=True)
        
        self.version_history: Dict[str, List[DashboardVersion]] = {}
        self.comparison_history: List[ComparisonResult] = []
    
    async def capture_version(self, dashboard_name: str, port: int, 
                             version_id: str = None) -> DashboardVersion:
        """
        Erfasst aktuellen Zustand eines Dashboards
        
        1. Screenshot erstellen
        2. HTML hash berechnen
        3. Performance-Metriken messen
        4. Version speichern
        """
        version_id = version_id or datetime.now().strftime("%Y%m%d_%H%M%S")
        timestamp = datetime.now().isoformat()
        
        print(f"📸 Capturing {dashboard_name} v{version_id}...")
        
        # 1. HTML abrufen und hashen
        html_content = await self._fetch_html(port)
        html_hash = hashlib.md5(html_content.encode()).hexdigest()[:16]
        
        # 2. Performance-Metriken
        metrics = await self._measure_performance(port)
        
        # 3. Screenshot (falls Playwright verfügbar)
        screenshot_path = await self._capture_screenshot(dashboard_name, port, version_id)
        
        version = DashboardVersion(
            dashboard_name=dashboard_name,
            version_id=version_id,
            screenshot_path=screenshot_path,
            metrics=metrics,
            html_hash=html_hash,
            timestamp=timestamp
        )
        
        # Speichern
        self._save_version(version)
        
        return version
    
    async def compare_versions(self, dashboard_name: str, 
                               baseline_id: str = None, 
                               current_id: str = None) -> ComparisonResult:
        """
        Vergleicht zwei Dashboard-Versionen
        
        Wenn keine IDs angegeben: Vergleicht letzte zwei Versionen
        """
        versions = self._load_versions(dashboard_name)
        
        if len(versions) < 2:
            return ComparisonResult(
                dashboard_name=dashboard_name,
                baseline_version="none",
                current_version="none",
                visual_diff_score=0.0,
                performance_delta={},
                breaking_changes=["Not enough versions to compare"],
                recommendations=["Capture more versions first"],
                timestamp=datetime.now().isoformat()
            )
        
        # Default: letzte zwei Versionen
        if not baseline_id or not current_id:
            baseline = versions[-2]
            current = versions[-1]
        else:
            baseline = next((v for v in versions if v.version_id == baseline_id), None)
            current = next((v for v in versions if v.version_id == current_id), None)
        
        if not baseline or not current:
            raise ValueError(f"Version not found: {baseline_id} or {current_id}")
        
        # Vergleiche durchführen
        visual_diff = self._compare_screenshots(baseline, current)
        perf_delta = self._compare_metrics(baseline, current)
        breaking_changes = self._detect_breaking_changes(baseline, current)
        recommendations = self._generate_recommendations(visual_diff, perf_delta, breaking_changes)
        
        result = ComparisonResult(
            dashboard_name=dashboard_name,
            baseline_version=baseline.version_id,
            current_version=current.version_id,
            visual_diff_score=visual_diff,
            performance_delta=perf_delta,
            breaking_changes=breaking_changes,
            recommendations=recommendations,
            timestamp=datetime.now().isoformat()
        )
        
        self._save_comparison(result)
        
        return result
    
    async def validate_current(self, dashboard_name: str, port: int) -> ComparisonResult:
        """
        Schnelle Validierung: Erfasst aktuelle Version und vergleicht mit letzter
        """
        # Aktuelle Version erfassen
        current = await self.capture_version(dashboard_name, port)
        
        # Mit letzter Version vergleichen (außer sich selbst)
        versions = self._load_versions(dashboard_name)
        if len(versions) >= 2:
            return await self.compare_versions(dashboard_name, 
                                              versions[-2].version_id, 
                                              current.version_id)
        else:
            return await self.compare_versions(dashboard_name)
    
    async def _fetch_html(self, port: int) -> str:
        """Holt HTML von Dashboard für Hash-Vergleich"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"http://localhost:{port}", 
                                      timeout=aiohttp.ClientTimeout(total=5)) as response:
                    return await response.text()
        except Exception as e:
            return f"<error>{e}</error>"
    
    async def _measure_performance(self, port: int) -> Dict[str, float]:
        """Misst Performance-Metriken"""
        import time
        
        start = time.time()
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"http://localhost:{port}", 
                                      timeout=aiohttp.ClientTimeout(total=10)):
                    load_time = time.time() - start
                    
                    return {
                        "load_time_seconds": round(load_time, 2),
                        "response_time_ms": round(load_time * 1000, 0)
                    }
        except Exception:
            return {
                "load_time_seconds": -1.0,
                "response_time_ms": -1.0
            }
    
    async def _capture_screenshot(self, dashboard_name: str, port: int, 
                                  version_id: str) -> Optional[Path]:
        """Erstellt Screenshot mit Playwright (falls verfügbar)"""
        try:
            from playwright.async_api import async_playwright
            
            screenshot_path = self.screenshots_path / f"{dashboard_name}_{version_id}.png"
            
            async with async_playwright() as p:
                browser = await p.chromium.launch()
                page = await browser.new_page(viewport={"width": 1920, "height": 1080})
                
                await page.goto(f"http://localhost:{port}")
                await page.wait_for_load_state("networkidle")
                await asyncio.sleep(1)  # Für Animationen
                
                await page.screenshot(path=str(screenshot_path), full_page=True)
                await browser.close()
                
                return screenshot_path
                
        except ImportError:
            print("   ⚠️ Playwright not available, skipping screenshot")
            return None
        except Exception as e:
            print(f"   ⚠️ Screenshot failed: {e}")
            return None
    
    def _compare_screenshots(self, baseline: DashboardVersion, 
                            current: DashboardVersion) -> float:
        """
        Vergleicht Screenshots (falls verfügbar)
        Returns: 0.0 = identisch, 1.0 = komplett verschieden
        """
        if not baseline.screenshot_path or not current.screenshot_path:
            # Fallback: HTML Hash Vergleich
            if baseline.html_hash == current.html_hash:
                return 0.0
            else:
                # Einfache Ähnlichkeit basierend auf Hash
                return 0.3  # Moderate Änderung angenommen
        
        try:
            from PIL import Image
            import numpy as np
            
            # Bilder laden und vergleichen
            img1 = Image.open(baseline.screenshot_path)
            img2 = Image.open(current.screenshot_path)
            
            if img1.size != img2.size:
                return 1.0  # Verschiedene Größen = große Änderung
            
            # Pixel-Vergleich
            arr1 = np.array(img1)
            arr2 = np.array(img2)
            
            diff = np.abs(arr1 - arr2).mean()
            normalized_diff = diff / 255.0  # Normalisieren auf 0-1
            
            return min(normalized_diff, 1.0)
            
        except ImportError:
            # Kein PIL verfügbar, Fallback zu Hash
            return 0.0 if baseline.html_hash == current.html_hash else 0.3
    
    def _compare_metrics(self, baseline: DashboardVersion, 
                        current: DashboardVersion) -> Dict[str, float]:
        """Vergleicht Performance-Metriken"""
        delta = {}
        
        for key in baseline.metrics:
            if key in current.metrics:
                baseline_val = baseline.metrics[key]
                current_val = current.metrics[key]
                
                if baseline_val > 0:
                    # Prozentuale Änderung
                    change = (current_val - baseline_val) / baseline_val
                    delta[key] = round(change, 3)
                else:
                    delta[key] = 0.0
        
        return delta
    
    def _detect_breaking_changes(self, baseline: DashboardVersion, 
                                current: DashboardVersion) -> List[str]:
        """Erkennt potenzielle Breaking Changes"""
        changes = []
        
        # Performance-Regression
        if "load_time_seconds" in current.metrics:
            if current.metrics["load_time_seconds"] > baseline.metrics.get("load_time_seconds", 0) * 1.5:
                changes.append(f"Performance regression: Load time increased significantly")
        
        # Error-Zustand
        if current.metrics.get("load_time_seconds", 0) < 0:
            changes.append("Dashboard not accessible - possible breaking change")
        
        # HTML Strukturänderung (heuristisch)
        if baseline.html_hash != current.html_hash:
            changes.append("HTML structure changed - manual review recommended")
        
        return changes
    
    def _generate_recommendations(self, visual_diff: float, 
                                 perf_delta: Dict[str, float],
                                 breaking_changes: List[str]) -> List[str]:
        """Generiert Empfehlungen basierend auf Vergleich"""
        recs = []
        
        if visual_diff > 0.8:
            recs.append("🚨 Major visual changes detected - immediate review required")
        elif visual_diff > 0.3:
            recs.append("⚠️ Moderate visual changes - schedule review")
        
        for metric, delta in perf_delta.items():
            if delta > 0.5:  # 50% langsamer
                recs.append(f"📉 Performance regression in {metric}: {delta:+.1%}")
            elif delta < -0.2:  # 20% schneller
                recs.append(f"📈 Performance improvement in {metric}: {abs(delta):.1%}")
        
        if not breaking_changes and visual_diff < 0.1:
            recs.append("✅ Changes appear safe for deployment")
        
        return recs
    
    def _save_version(self, version: DashboardVersion):
        """Speichert Version zu History"""
        versions = self._load_versions(version.dashboard_name)
        versions.append(version)
        
        # Nur letzte 20 Versionen behalten
        versions = versions[-20:]
        
        filepath = self.base_path / f"{version.dashboard_name}_versions.json"
        with open(filepath, "w") as f:
            json.dump([asdict(v) for v in versions], f, indent=2, 
                     default=lambda x: str(x) if isinstance(x, Path) else x)
    
    def _load_versions(self, dashboard_name: str) -> List[DashboardVersion]:
        """Lädt Version History"""
        filepath = self.base_path / f"{dashboard_name}_versions.json"
        
        if not filepath.exists():
            return []
        
        with open(filepath) as f:
            data = json.load(f)
            return [DashboardVersion(**v) for v in data]
    
    def _save_comparison(self, result: ComparisonResult):
        """Speichert Vergleichsergebnis"""
        self.comparison_history.append(result)
        
        filepath = self.base_path / "comparison_history.json"
        with open(filepath, "w") as f:
            json.dump([asdict(c) for c in self.comparison_history[-50:]], 
                     f, indent=2)
    
    def get_validation_report(self) -> str:
        """Generiert menschenlesbaren Validierungs-Report"""
        lines = [
            "# 📊 Dashboard Validation Report",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            ""
        ]
        
        for dashboard_file in self.base_path.glob("*_versions.json"):
            dashboard_name = dashboard_file.stem.replace("_versions", "")
            versions = self._load_versions(dashboard_name)
            
            lines.append(f"## {dashboard_name}")
            lines.append(f"- Total versions captured: {len(versions)}")
            
            if versions:
                latest = versions[-1]
                lines.append(f"- Latest version: {latest.version_id}")
                lines.append(f"- Load time: {latest.metrics.get('load_time_seconds', 'N/A')}s")
            
            lines.append("")
        
        return "\n".join(lines)


# ═══════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════

async def main():
    """Demo: Validation System"""
    validator = DashboardValidationSystem()
    
    print("📊 Dashboard Validation System Demo")
    print("=" * 50)
    
    # Annahme: Dashboards laufen auf Ports 8501-8504
    dashboards = [
        ("Research Lab", 8501),
        ("AI Production", 8502),
        ("Master Sommelier", 8503),
        ("Navigation Hub", 8504)
    ]
    
    for name, port in dashboards:
        try:
            version = await validator.capture_version(name, port)
            print(f"✅ Captured {name} v{version.version_id}")
        except Exception as e:
            print(f"❌ Failed to capture {name}: {e}")
    
    # Vergleiche erstellen
    print("\n📈 Comparing versions...")
    for name, port in dashboards:
        try:
            comparison = await validator.validate_current(name, port)
            print(f"\n{name}:")
            print(f"  Visual diff: {comparison.visual_diff_score:.1%}")
            print(f"  Breaking changes: {len(comparison.breaking_changes)}")
            for rec in comparison.recommendations[:2]:
                print(f"  → {rec}")
        except Exception as e:
            print(f"❌ Comparison failed for {name}: {e}")
    
    # Report
    print("\n" + validator.get_validation_report())


if __name__ == "__main__":
    asyncio.run(main())
