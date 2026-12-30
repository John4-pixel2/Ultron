#!/usr/bin/env python3
"""
🎯 Unified Screenshot Evaluation & Interface Standardization System
Vereinheitlichtes Screenshot-Sammel-, Bewertungs- und Interface-System
"""

import asyncio
import base64
import hashlib
import json
import io
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import cv2
    import numpy as np
    from PIL import Image, ImageChops
    CV2_AVAILABLE = True
    PIL_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    try:
        from PIL import Image, ImageChops
        PIL_AVAILABLE = True
    except ImportError:
        PIL_AVAILABLE = False


class ScreenshotType(Enum):
    """Screenshot-Kategorien"""
    DASHBOARD_STATE = "dashboard_state"
    UI_COMPONENT = "ui_component" 
    VISUAL_REGRESSION = "visual_regression"
    RESPONSIVE_TEST = "responsive_test"
    ERROR_CAPTURE = "error_capture"
    DISCOVERY_TAB = "discovery_tab"


class EvaluationScore(Enum):
    """Bewertungs-Level"""
    EXCELLENT = 5.0
    GOOD = 4.0
    ACCEPTABLE = 3.0
    NEEDS_IMPROVEMENT = 2.0
    POOR = 1.0


@dataclass
class ScreenshotMetadata:
    """Metadaten für Screenshots"""
    screenshot_id: str
    type: ScreenshotType
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())
    url: Optional[str] = None
    viewport: Dict[str, int] = field(default_factory=dict)
    component_name: Optional[str] = None
    test_context: Dict[str, Any] = field(default_factory=dict)
    file_path: Optional[Path] = None
    file_size_kb: float = 0.0
    image_hash: Optional[str] = None


@dataclass
class ScreenshotEvaluation:
    """Bewertungsergebnis"""
    screenshot_id: str
    overall_score: float
    visual_quality_score: float
    ui_consistency_score: float
    accessibility_score: float
    performance_score: float
    issues_found: List[Dict[str, Any]] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
    evaluated_at: str = field(default_factory=lambda: datetime.now().isoformat())


class UnifiedScreenshotSystem:
    """
    🎯 Zentrales Screenshot-System
    
    Features:
    - Einheitliche Speicherung & Metadaten
    - Automatische Bewertung & Scoring
    - Interface-Standardisierung
    - Visual Regression Detection
    - Performance Monitoring
    """
    
    def __init__(self, base_path: Path = None):
        self.base_path = base_path or Path.cwd()
        self.system_path = self.base_path / "unified_screenshot_system"
        self.system_path.mkdir(exist_ok=True)
        
        # Storage-Struktur
        self.screenshots_path = self.system_path / "screenshots"
        self.screenshots_path.mkdir(exist_ok=True)
        
        self.metadata_path = self.system_path / "metadata"
        self.metadata_path.mkdir(exist_ok=True)
        
        self.evaluations_path = self.system_path / "evaluations"
        self.evaluations_path.mkdir(exist_ok=True)
        
        self.baselines_path = self.system_path / "baselines"
        self.baselines_path.mkdir(exist_ok=True)
        
        # Database files
        self.screenshots_db = self.system_path / "screenshots_db.json"
        self.evaluations_db = self.system_path / "evaluations_db.json"
        
        self._load_existing_data()
    
    def _load_existing_data(self):
        """Lade existierende Daten"""
        if self.screenshots_db.exists():
            with open(self.screenshots_db, 'r') as f:
                self.screenshots = json.load(f)
        else:
            self.screenshots = {}
            
        if self.evaluations_db.exists():
            with open(self.evaluations_db, 'r') as f:
                self.evaluations = json.load(f)
        else:
            self.evaluations = {}
    
    def _save_data(self):
        """Speichere Daten"""
        with open(self.screenshots_db, 'w') as f:
            json.dump(self.screenshots, f, indent=2, default=str)
        with open(self.evaluations_db, 'w') as f:
            json.dump(self.evaluations, f, indent=2, default=str)
    
    def capture_screenshot(self, 
                         screenshot_data: bytes,
                         screenshot_type: ScreenshotType,
                         metadata: Dict[str, Any] = None) -> str:
        """
        Erfasse und speichere Screenshot mit Metadaten
        """
        if not PIL_AVAILABLE:
            raise ImportError("PIL (Pillow) is required for image processing. Install with: pip install Pillow")
        
        # Generate unique ID
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        screenshot_id = f"{screenshot_type.value}_{timestamp}_{len(self.screenshots)}"
        
        # Save image file
        filename = f"{screenshot_id}.png"
        file_path = self.screenshots_path / filename
        
        # Convert and save
        image = Image.open(io.BytesIO(screenshot_data))
        image.save(file_path, 'PNG')
        
        # Calculate image hash
        image_hash = hashlib.md5(screenshot_data).hexdigest()
        
        # Create metadata
        meta = ScreenshotMetadata(
            screenshot_id=screenshot_id,
            type=screenshot_type,
            url=metadata.get('url') if metadata else None,
            viewport=metadata.get('viewport', {}) if metadata else {},
            component_name=metadata.get('component_name') if metadata else None,
            test_context=metadata.get('test_context', {}) if metadata else {},
            file_path=file_path,
            file_size_kb=file_path.stat().st_size / 1024,
            image_hash=image_hash
        )
        
        # Store in database
        self.screenshots[screenshot_id] = {
            'metadata': meta.__dict__,
            'captured_at': datetime.now().isoformat()
        }
        
        self._save_data()
        return screenshot_id
    
    def evaluate_screenshot(self, screenshot_id: str) -> ScreenshotEvaluation:
        """
        Bewerte einen Screenshot automatisch
        """
        if not PIL_AVAILABLE:
            raise ImportError("PIL (Pillow) is required for image processing. Install with: pip install Pillow")
        
        if screenshot_id not in self.screenshots:
            raise ValueError(f"Screenshot {screenshot_id} not found")
        
        screenshot_info = self.screenshots[screenshot_id]
        metadata = screenshot_info['metadata']
        file_path = Path(metadata['file_path'])
        
        # Load image for analysis
        image = Image.open(file_path)
        
        # Visual Quality Analysis
        visual_score = self._analyze_visual_quality(image)
        
        # UI Consistency Analysis
        ui_score = self._analyze_ui_consistency(image, metadata)
        
        # Accessibility Analysis
        accessibility_score = self._analyze_accessibility(image)
        
        # Performance Analysis
        performance_score = self._analyze_performance(metadata)
        
        # Calculate overall score
        overall_score = (visual_score * 0.3 + 
                        ui_score * 0.3 + 
                        accessibility_score * 0.2 + 
                        performance_score * 0.2)
        
        # Generate recommendations
        issues, recommendations = self._generate_recommendations(
            visual_score, ui_score, accessibility_score, performance_score
        )
        
        evaluation = ScreenshotEvaluation(
            screenshot_id=screenshot_id,
            overall_score=overall_score,
            visual_quality_score=visual_score,
            ui_consistency_score=ui_score,
            accessibility_score=accessibility_score,
            performance_score=performance_score,
            issues_found=issues,
            recommendations=recommendations
        )
        
        # Store evaluation
        self.evaluations[screenshot_id] = evaluation.__dict__
        self._save_data()
        
        return evaluation
    
    def _analyze_visual_quality(self, image: Image.Image) -> float:
        """Analysiere visuelle Qualität"""
        score = 5.0
        
        # Check resolution
        width, height = image.size
        if width < 800 or height < 600:
            score -= 1.0
        
        # Check for blurriness (simplified)
        if CV2_AVAILABLE:
            img_array = np.array(image)
            if len(img_array.shape) == 3:
                gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            else:
                gray = img_array
                
            # Simple sharpness metric
            laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
            if laplacian_var < 100:  # Too blurry
                score -= 1.5
        else:
            # Fallback: basic image size check
            if width * height < 400000:  # Less than 0.4MP
                score -= 1.0
        
        return max(1.0, score)
    
    def _analyze_ui_consistency(self, image: Image.Image, metadata: Dict) -> float:
        """Analysiere UI-Konsistenz"""
        score = 5.0
        
        # Check for common UI patterns
        if CV2_AVAILABLE:
            img_array = np.array(image)
        else:
            # Fallback: basic checks only
            pass
        
        # Check component name consistency
        if metadata.get('component_name'):
            # Check if component follows naming conventions
            component_name = metadata['component_name']
            if not component_name.replace('_', '').replace('-', '').isalnum():
                score -= 0.5
        
        return max(1.0, score)
    
    def _analyze_accessibility(self, image: Image.Image) -> float:
        """Analysiere Barrierefreiheit"""
        score = 5.0
        
        # Simplified accessibility checks
        # In production, this would use color contrast analysis
        
        return max(1.0, score)
    
    def _analyze_performance(self, metadata: Dict) -> float:
        """Analysiere Performance"""
        score = 5.0
        
        # File size check
        file_size_kb = metadata.get('file_size_kb', 0)
        if file_size_kb > 500:  # Too large
            score -= 1.0
        elif file_size_kb > 200:  # A bit large
            score -= 0.5
        
        return max(1.0, score)
    
    def _generate_recommendations(self, visual: float, ui: float, 
                                 accessibility: float, performance: float) -> Tuple[List, List]:
        """Generiere Empfehlungen basierend auf Scores"""
        issues = []
        recommendations = []
        
        if visual < 3.0:
            issues.append({"type": "visual", "severity": "high", "description": "Low visual quality"})
            recommendations.append("Increase image resolution and check for blurriness")
        
        if ui < 3.0:
            issues.append({"type": "ui", "severity": "medium", "description": "UI inconsistency detected"})
            recommendations.append("Review component alignment and naming conventions")
        
        if accessibility < 3.0:
            issues.append({"type": "accessibility", "severity": "high", "description": "Accessibility issues"})
            recommendations.append("Improve color contrast and add alternative text")
        
        if performance < 3.0:
            issues.append({"type": "performance", "severity": "medium", "description": "Performance concerns"})
            recommendations.append("Optimize image size and compression")
        
        return issues, recommendations
    
    def compare_with_baseline(self, screenshot_id: str, baseline_name: str) -> Dict[str, Any]:
        """Vergleiche Screenshot mit Baseline"""
        if screenshot_id not in self.screenshots:
            raise ValueError(f"Screenshot {screenshot_id} not found")
        
        baseline_path = self.baselines_path / f"{baseline_name}.png"
        if not baseline_path.exists():
            raise ValueError(f"Baseline {baseline_name} not found")
        
        current_img = Image.open(self.screenshots[screenshot_id]['metadata']['file_path'])
        baseline_img = Image.open(baseline_path)
        
        # Calculate difference
        diff = ImageChops.difference(current_img, baseline_img)
        
        # Calculate percentage difference
        diff_pixels = np.array(diff).sum()
        total_pixels = current_img.size[0] * current_img.size[1] * 255 * 3  # RGB
        diff_percentage = (diff_pixels / total_pixels) * 100
        
        return {
            "diff_percentage": diff_percentage,
            "diff_image_path": self.screenshots_path / f"diff_{screenshot_id}_{baseline_name}.png",
            "significant_changes": diff_percentage > 5.0,  # 5% threshold
            "comparison_timestamp": datetime.now().isoformat()
        }
    
    def get_dashboard_summary(self) -> Dict[str, Any]:
        """Generiere Dashboard-Übersicht"""
        total_screenshots = len(self.screenshots)
        total_evaluations = len(self.evaluations)
        
        # Calculate average scores
        if self.evaluations:
            if CV2_AVAILABLE:
                import numpy as np
                avg_scores = {
                    "overall": np.mean([e['overall_score'] for e in self.evaluations.values()]),
                    "visual": np.mean([e['visual_quality_score'] for e in self.evaluations.values()]),
                    "ui": np.mean([e['ui_consistency_score'] for e in self.evaluations.values()]),
                    "accessibility": np.mean([e['accessibility_score'] for e in self.evaluations.values()]),
                    "performance": np.mean([e['performance_score'] for e in self.evaluations.values()])
                }
            else:
                # Fallback without numpy
                overall_scores = [e['overall_score'] for e in self.evaluations.values()]
                visual_scores = [e['visual_quality_score'] for e in self.evaluations.values()]
                ui_scores = [e['ui_consistency_score'] for e in self.evaluations.values()]
                accessibility_scores = [e['accessibility_score'] for e in self.evaluations.values()]
                performance_scores = [e['performance_score'] for e in self.evaluations.values()]
                
                avg_scores = {
                    "overall": sum(overall_scores) / len(overall_scores) if overall_scores else 0,
                    "visual": sum(visual_scores) / len(visual_scores) if visual_scores else 0,
                    "ui": sum(ui_scores) / len(ui_scores) if ui_scores else 0,
                    "accessibility": sum(accessibility_scores) / len(accessibility_scores) if accessibility_scores else 0,
                    "performance": sum(performance_scores) / len(performance_scores) if performance_scores else 0
                }
        else:
            avg_scores = {"overall": 0, "visual": 0, "ui": 0, "accessibility": 0, "performance": 0}
        
        # Type distribution
        type_counts = {}
        for screenshot in self.screenshots.values():
            screenshot_type = screenshot['metadata']['type']
            type_counts[screenshot_type] = type_counts.get(screenshot_type, 0) + 1
        
        return {
            "total_screenshots": total_screenshots,
            "total_evaluations": total_evaluations,
            "average_scores": avg_scores,
            "type_distribution": type_counts,
            "system_health": "healthy" if avg_scores["overall"] >= 3.0 else "needs_attention",
            "last_updated": datetime.now().isoformat()
        }


# Interface-Standardisierung
class StandardizedScreenshotInterface:
    """
    Standardisierte Interface für alle Screenshot-Operationen
    """
    
    def __init__(self, system: UnifiedScreenshotSystem):
        self.system = system
    
    async def capture_dashboard_state(self, url: str = None) -> str:
        """Standardisierte Dashboard-State Capture"""
        # This would integrate with your existing dashboard_screenshot_system.py
        pass
    
    async def capture_ui_component(self, component_name: str, 
                                 selector: str = None) -> str:
        """Standardisierte UI-Component Capture"""
        pass
    
    async def run_visual_regression_test(self, url: str, 
                                       baseline_name: str) -> Dict[str, Any]:
        """Standardisierter Visual Regression Test"""
        pass
    
    def generate_improvement_report(self) -> str:
        """Generiere Verbesserungs-Report"""
        summary = self.system.get_dashboard_summary()
        
        report = [
            "# 🎯 Screenshot System Improvement Report",
            f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            "",
            "## 📊 System Status",
            f"- Total Screenshots: {summary['total_screenshots']}",
            f"- Total Evaluations: {summary['total_evaluations']}",
            f"- System Health: {summary['system_health']}",
            "",
            "## 📈 Average Scores",
            f"- Overall: {summary['average_scores']['overall']:.2f}/5.0",
            f"- Visual Quality: {summary['average_scores']['visual']:.2f}/5.0",
            f"- UI Consistency: {summary['average_scores']['ui']:.2f}/5.0",
            f"- Accessibility: {summary['average_scores']['accessibility']:.2f}/5.0",
            f"- Performance: {summary['average_scores']['performance']:.2f}/5.0",
            "",
            "## 📋 Type Distribution"
        ]
        
        for screenshot_type, count in summary['type_distribution'].items():
            report.append(f"- {screenshot_type}: {count}")
        
        return "\n".join(report)


# Global instance
_unified_system: Optional[UnifiedScreenshotSystem] = None

def get_unified_screenshot_system() -> UnifiedScreenshotSystem:
    """Get or create unified screenshot system"""
    global _unified_system
    if _unified_system is None:
        _unified_system = UnifiedScreenshotSystem()
    return _unified_system
