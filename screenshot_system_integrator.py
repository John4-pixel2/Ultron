#!/usr/bin/env python3
"""
🔧 Screenshot System Integration Script
Integriert alle existierenden Screenshot-Systeme in das neue Unified System
"""

import json
import shutil
from pathlib import Path
from typing import Dict, List, Any

from unified_screenshot_system import (
    UnifiedScreenshotSystem, 
    ScreenshotType, 
    get_unified_screenshot_system
)


class ScreenshotSystemIntegrator:
    """
    Migriert und vereinheitlicht alle existierenden Screenshot-Systeme
    """
    
    def __init__(self):
        self.unified_system = get_unified_screenshot_system()
        self.project_root = Path.cwd()
        
    def migrate_dashboard_screenshot_system(self):
        """Migriere Dashboard Screenshot System"""
        print("🔄 Migrating Dashboard Screenshot System...")
        
        dashboard_screenshots = self.project_root / "dashboard_screenshots"
        if not dashboard_screenshots.exists():
            print("   ℹ️ No dashboard screenshots found")
            return
        
        # Migrate JSON metadata files
        for json_file in dashboard_screenshots.glob("screenshot_*.json"):
            try:
                with open(json_file, 'r') as f:
                    metadata = json.load(f)
                
                # Convert to unified format
                screenshot_id = self.unified_system.capture_screenshot(
                    screenshot_data=b'',  # No actual image data in JSON
                    screenshot_type=ScreenshotType.DASHBOARD_STATE,
                    metadata={
                        'url': metadata.get('url'),
                        'viewport': metadata.get('viewport', {}),
                        'component_name': metadata.get('title'),
                        'test_context': metadata
                    }
                )
                
                print(f"   ✅ Migrated: {json_file.name} -> {screenshot_id}")
                
            except Exception as e:
                print(f"   ❌ Failed to migrate {json_file.name}: {e}")
    
    def migrate_visual_testing_screenshots(self):
        """Migriere Visual Testing Screenshots"""
        print("🔄 Migrating Visual Testing Screenshots...")
        
        vt_screenshots = self.project_root / "research_lab" / "visual_testing" / "screenshots"
        if not vt_screenshots.exists():
            print("   ℹ️ No visual testing screenshots found")
            return
        
        for img_file in vt_screenshots.glob("*.png"):
            try:
                # Read image data
                with open(img_file, 'rb') as f:
                    image_data = f.read()
                
                # Extract metadata from filename or create default
                filename_parts = img_file.stem.split('_')
                component_name = "visual_test_" + img_file.stem
                
                screenshot_id = self.unified_system.capture_screenshot(
                    screenshot_data=image_data,
                    screenshot_type=ScreenshotType.VISUAL_REGRESSION,
                    metadata={
                        'component_name': component_name,
                        'viewport': {'width': 1920, 'height': 1080},  # Default
                        'test_context': {
                            'source': 'visual_testing_lab',
                            'original_filename': img_file.name
                        }
                    }
                )
                
                print(f"   ✅ Migrated: {img_file.name} -> {screenshot_id}")
                
            except Exception as e:
                print(f"   ❌ Failed to migrate {img_file.name}: {e}")
    
    def migrate_browser_use_screenshots(self):
        """Migriere BrowserUse Screenshots"""
        print("🔄 Migrating BrowserUse Screenshots...")
        
        bu_screenshots = self.project_root / "research_lab" / "browser_use_lab" / "screenshots"
        if not bu_screenshots.exists():
            print("   ℹ️ No browser use screenshots found")
            return
        
        for img_file in bu_screenshots.glob("*.png"):
            try:
                with open(img_file, 'rb') as f:
                    image_data = f.read()
                
                screenshot_id = self.unified_system.capture_screenshot(
                    screenshot_data=image_data,
                    screenshot_type=ScreenshotType.DISCOVERY_TAB,
                    metadata={
                        'component_name': f"browser_use_{img_file.stem}",
                        'viewport': {'width': 1920, 'height': 1080},
                        'test_context': {
                            'source': 'browser_use_lab',
                            'original_filename': img_file.name,
                            'type': 'autonomous_learning'
                        }
                    }
                )
                
                print(f"   ✅ Migrated: {img_file.name} -> {screenshot_id}")
                
            except Exception as e:
                print(f"   ❌ Failed to migrate {img_file.name}: {e}")
    
    def create_baselines_from_best_screenshots(self):
        """Erstelle Baselines von den besten Screenshots"""
        print("🎯 Creating baselines from best screenshots...")
        
        # Evaluate all screenshots first
        for screenshot_id in list(self.unified_system.screenshots.keys()):
            try:
                self.unified_system.evaluate_screenshot(screenshot_id)
            except Exception as e:
                print(f"   ⚠️ Could not evaluate {screenshot_id}: {e}")
        
        # Find best screenshots by type
        best_by_type = {}
        
        for screenshot_id, evaluation in self.unified_system.evaluations.items():
            screenshot_type = self.unified_system.screenshots[screenshot_id]['metadata']['type']
            score = evaluation['overall_score']
            
            if screenshot_type not in best_by_type or score > best_by_type[screenshot_type]['score']:
                best_by_type[screenshot_type] = {
                    'id': screenshot_id,
                    'score': score
                }
        
        # Create baselines
        for screenshot_type, best in best_by_type.items():
            if best['score'] >= 4.0:  # Only create baseline from good screenshots
                source_path = Path(self.unified_system.screenshots[best['id']]['metadata']['file_path'])
                baseline_path = self.unified_system.baselines_path / f"{screenshot_type}_baseline.png"
                
                shutil.copy2(source_path, baseline_path)
                print(f"   ✅ Created baseline: {screenshot_type} (score: {best['score']:.2f})")
            else:
                print(f"   ⚠️ No good baseline for {screenshot_type} (best score: {best['score']:.2f})")
    
    def generate_integration_report(self) -> str:
        """Generiere Integrations-Report"""
        summary = self.unified_system.get_dashboard_summary()
        
        report = [
            "# 🎯 Screenshot System Integration Report",
            f"Generated: {summary['last_updated'][:19].replace('T', ' ')}",
            "",
            "## 📊 Integration Summary",
            f"- Total Screenshots Migrated: {summary['total_screenshots']}",
            f"- Screenshots Evaluated: {summary['total_evaluations']}",
            f"- System Health: {summary['system_health'].upper()}",
            "",
            "## 📈 Quality Metrics",
            f"- Overall Average Score: {summary['average_scores']['overall']:.2f}/5.0",
            f"- Visual Quality: {summary['average_scores']['visual']:.2f}/5.0",
            f"- UI Consistency: {summary['average_scores']['ui']:.2f}/5.0",
            f"- Accessibility: {summary['average_scores']['accessibility']:.2f}/5.0",
            f"- Performance: {summary['average_scores']['performance']:.2f}/5.0",
            "",
            "## 📋 Screenshot Types",
        ]
        
        for screenshot_type, count in summary['type_distribution'].items():
            report.append(f"- {screenshot_type.replace('_', ' ').title()}: {count}")
        
        report.extend([
            "",
            "## 🎯 Next Steps",
            "1. Review low-scoring screenshots and improve UI components",
            "2. Use baselines for automated regression testing",
            "3. Set up continuous monitoring with the unified system",
            "4. Integrate with CI/CD pipeline for automated UI testing",
            "",
            "## 🔧 System Benefits",
            "✅ Unified storage and metadata management",
            "✅ Automated quality evaluation",
            "✅ Standardized interface across all tools",
            "✅ Performance monitoring and optimization",
            "✅ Baseline-driven regression testing"
        ])
        
        return "\n".join(report)
    
    def run_full_integration(self):
        """Führe vollständige Integration durch"""
        print("🚀 Starting Full Screenshot System Integration...")
        print("=" * 60)
        
        # Migrate all existing systems
        self.migrate_dashboard_screenshot_system()
        self.migrate_visual_testing_screenshots()
        self.migrate_browser_use_screenshots()
        
        print("\n" + "=" * 60)
        print("🎯 Creating Baselines...")
        self.create_baselines_from_best_screenshots()
        
        print("\n" + "=" * 60)
        print("📊 Generating Report...")
        report = self.generate_integration_report()
        
        # Save report
        report_path = self.unified_system.system_path / "integration_report.md"
        with open(report_path, 'w') as f:
            f.write(report)
        
        print(f"\n✅ Integration Complete!")
        print(f"📄 Report saved: {report_path}")
        print(f"📁 Unified system path: {self.unified_system.system_path}")
        
        return report


if __name__ == "__main__":
    integrator = ScreenshotSystemIntegrator()
    report = integrator.run_full_integration()
    print("\n" + report)
