#!/usr/bin/env python3
"""
SYSTEM LEARNING ENGINE
Implementiert kontinuierliches Lernen aus Meilensteinen und Erfolgen
"""

import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Any, Optional

class SystemLearningEngine:
    def __init__(self):
        self.learning_dir = Path(".learning")
        self.milestone_dir = Path(".milestones")
        self.knowledge_base = Path(".knowledge_base")
        
        # Ensure directories exist
        for directory in [self.learning_dir, self.milestone_dir, self.knowledge_base]:
            directory.mkdir(exist_ok=True)
        
        self.learning_data = {
            "engine_version": "1.0",
            "last_update": datetime.now().isoformat(),
            "total_milestones": 0,
            "learned_patterns": [],
            "success_metrics": {},
            "evolution_history": [],
            "current_capabilities": [],
            "future_predictions": {}
        }
    
    def load_milestone_data(self) -> List[Dict]:
        """Lade alle Meilenstein-Daten"""
        milestones = []
        
        for milestone_file in self.milestone_dir.glob("milestone_*.json"):
            try:
                with open(milestone_file, 'r', encoding='utf-8') as f:
                    milestone_data = json.load(f)
                    milestones.append(milestone_data)
            except Exception as e:
                print(f"Fehler beim Laden {milestone_file}: {e}")
        
        # Sortiere nach Datum
        milestones.sort(key=lambda x: x.get('timestamp', ''))
        return milestones
    
    def extract_patterns_from_milestones(self, milestones: List[Dict]) -> List[Dict]:
        """Extrahiere Patterns aus allen Meilensteinen"""
        all_patterns = []
        
        for milestone in milestones:
            if 'patterns' in milestone:
                for pattern_name, pattern_data in milestone['patterns'].items():
                    pattern_entry = {
                        "pattern_name": pattern_name,
                        "description": pattern_data.get('description', ''),
                        "implementation": pattern_data.get('implementation', {}),
                        "success_rate": pattern_data.get('success_rate', 0),
                        "applicable_to": pattern_data.get('applicable_to', []),
                        "source_milestone": milestone.get('milestone_id', ''),
                        "timestamp": milestone.get('timestamp', ''),
                        "usage_count": 0,
                        "last_used": None
                    }
                    all_patterns.append(pattern_entry)
        
        return all_patterns
    
    def analyze_success_trends(self, milestones: List[Dict]) -> Dict[str, Any]:
        """Analysiere Erfolgstrends über Zeit"""
        trends = {
            "success_rate_evolution": [],
            "capability_growth": [],
            "roi_development": [],
            "complexity_progression": []
        }
        
        for i, milestone in enumerate(milestones):
            timestamp = milestone.get('timestamp', '')
            
            # Success Rate Evolution
            if 'evidence' in milestone:
                evidence = milestone['evidence']
                if 'performance_metrics' in evidence:
                    metrics = evidence['performance_metrics']
                    success_rate = metrics.get('success_rate', 0)
                    trends["success_rate_evolution"].append({
                        "timestamp": timestamp,
                        "success_rate": success_rate,
                        "milestone_index": i
                    })
            
            # Capability Growth
            if 'evidence' in milestone:
                evidence = milestone['evidence']
                if 'technical_proof' in evidence:
                    capabilities = [k for k, v in evidence['technical_proof'].items() if v]
                    trends["capability_growth"].append({
                        "timestamp": timestamp,
                        "capability_count": len(capabilities),
                        "capabilities": capabilities,
                        "milestone_index": i
                    })
            
            # ROI Development
            if 'evidence' in milestone:
                evidence = milestone['evidence']
                if 'strategy_analysis' in evidence:
                    strategy = evidence['strategy_analysis']
                    if 'confidence' in strategy:
                        trends["roi_development"].append({
                            "timestamp": timestamp,
                            "confidence": strategy['confidence'],
                            "milestone_index": i
                        })
        
        return trends
    
    def predict_future_capabilities(self, patterns: List[Dict], trends: Dict) -> Dict[str, Any]:
        """Vorhersage zukünftiger Fähigkeiten"""
        predictions = {
            "next_capabilities": [],
            "success_probability": 0,
            "complexity_level": "current",
            "estimated_timeline": {},
            "risk_assessment": {}
        }
        
        # Analysiere aktuelle Patterns
        if patterns:
            avg_success_rate = sum(p['success_rate'] for p in patterns) / len(patterns)
            predictions["success_probability"] = min(avg_success_rate, 95)
        
        # Vorhersage basierend auf Trends
        if trends["capability_growth"]:
            latest_capabilities = trends["capability_growth"][-1]["capability_count"]
            next_capabilities = latest_capabilities + 2  # Conservative estimate
            predictions["next_capabilities"] = [
                f"Capability_{i+1}" for i in range(next_capabilities)
            ]
        
        # Timeline Vorhersage
        predictions["estimated_timeline"] = {
            "next_milestone": "1-2 Wochen",
            "full_automation": "4-6 Wochen",
            "production_ready": "6-8 weeks",
            "ecosystem": "8-12 weeks"
        }
        
        # Risk Assessment
        predictions["risk_assessment"] = {
            "technical_risk": "LOW",
            "complexity_risk": "MEDIUM",
            "resource_risk": "LOW",
            "timeline_risk": "MEDIUM"
        }
        
        return predictions
    
    def generate_learning_insights(self, milestones: List[Dict], patterns: List[Dict], trends: Dict) -> Dict[str, Any]:
        """Generiere Lern-Erkenntnisse"""
        insights = {
            "key_learnings": [],
            "repeating_patterns": [],
            "breakthrough_moments": [],
            "optimization_opportunities": [],
            "knowledge_gaps": []
        }
        
        # Key Learnings
        for milestone in milestones:
            if 'learnings' in milestone:
                learnings = milestone['learnings']
                if 'technical_learnings' in learnings:
                    for learning, description in learnings['technical_learnings'].items():
                        insights["key_learnings"].append({
                            "learning": learning,
                            "description": description,
                            "source_milestone": milestone.get('milestone_id', ''),
                            "timestamp": milestone.get('timestamp', '')
                        })
        
        # Repeating Patterns
        pattern_names = [p['pattern_name'] for p in patterns]
        pattern_counts = {}
        for name in pattern_names:
            pattern_counts[name] = pattern_counts.get(name, 0) + 1
        
        insights["repeating_patterns"] = [
            {"pattern": name, "frequency": count}
            for name, count in pattern_counts.items()
            if count > 1
        ]
        
        # Breakthrough Moments
        for milestone in milestones:
            if milestone.get('success_level') == 'BREAKTHROUGH':
                insights["breakthrough_moments"].append({
                    "milestone_id": milestone.get('milestone_id', ''),
                    "title": milestone.get('title', ''),
                    "timestamp": milestone.get('timestamp', ''),
                    "impact": "High"
                })
        
        # Optimization Opportunities
        if trends["success_rate_evolution"]:
            latest_success = trends["success_rate_evolution"][-1]["success_rate"]
            # Handle both string and numeric values
            try:
                success_value = float(latest_success)
                if success_value < 100:
                    insights["optimization_opportunities"].append({
                        "area": "Success Rate Improvement",
                        "current": success_value,
                        "target": 100,
                        "potential": f"{100 - success_value}% improvement"
                    })
            except (ValueError, TypeError):
                # Skip if value cannot be converted to float
                pass
        
        return insights
    
    def create_adaptive_recommendations(self, insights: Dict, predictions: Dict) -> List[Dict]:
        """Erstelle adaptive Empfehlungen"""
        recommendations = []
        
        # Basierend auf Insights
        if insights["optimization_opportunities"]:
            for opportunity in insights["optimization_opportunities"]:
                recommendations.append({
                    "type": "optimization",
                    "priority": "HIGH",
                    "description": f"Optimize {opportunity['area']}",
                    "action": f"Improve from {opportunity['current']}% to {opportunity['target']}%",
                    "impact": opportunity['potential']
                })
        
        # Basierend auf Knowledge Gaps
        if insights["knowledge_gaps"]:
            for gap in insights["knowledge_gaps"]:
                recommendations.append({
                    "type": "knowledge",
                    "priority": "MEDIUM",
                    "description": f"Address knowledge gap: {gap}",
                    "action": "Research and implement missing capabilities",
                    "impact": "Improved system capabilities"
                })
        
        # Basierend auf Predictions
        if predictions["success_probability"] < 90:
            recommendations.append({
                "type": "risk_mitigation",
                "priority": "HIGH",
                "description": "Improve success probability",
                "action": "Focus on proven patterns and reduce complexity",
                "impact": f"Increase success rate to >90%"
            })
        
        return recommendations
    
    def update_knowledge_base(self, learning_data: Dict) -> None:
        """Aktualisiere die Wissensbasis"""
        knowledge_file = self.knowledge_base / "system_learning_knowledge.json"
        
        # Lade existierende Wissensbasis
        existing_knowledge = {}
        if knowledge_file.exists():
            try:
                with open(knowledge_file, 'r', encoding='utf-8') as f:
                    existing_knowledge = json.load(f)
            except:
                pass
        
        # Update mit neuen Daten
        existing_knowledge.update(learning_data)
        existing_knowledge["last_update"] = datetime.now().isoformat()
        
        # Speichere aktualisierte Wissensbasis
        with open(knowledge_file, 'w', encoding='utf-8') as f:
            json.dump(existing_knowledge, f, indent=2, ensure_ascii=False)
        
        print(f"Wissensbasis aktualisiert: {knowledge_file}")
    
    def generate_learning_report(self) -> str:
        """Generiere Lern-Bericht"""
        # Lade alle Daten
        milestones = self.load_milestone_data()
        patterns = self.extract_patterns_from_milestones(milestones)
        trends = self.analyze_success_trends(milestones)
        predictions = self.predict_future_capabilities(patterns, trends)
        insights = self.generate_learning_insights(milestones, patterns, trends)
        recommendations = self.create_adaptive_recommendations(insights, predictions)
        
        # Aktualisiere Learning Data
        self.learning_data.update({
            "total_milestones": len(milestones),
            "learned_patterns": patterns,
            "success_metrics": trends,
            "evolution_history": milestones,
            "current_capabilities": [p['pattern_name'] for p in patterns],
            "future_predictions": predictions,
            "insights": insights,
            "recommendations": recommendations
        })
        
        # Speichere in Wissensbasis
        self.update_knowledge_base(self.learning_data)
        
        # Erstelle Bericht
        report = f"""
# SYSTEM LEARNING REPORT
## Generated: {datetime.now().isoformat()}

## OVERVIEW
- Total Milestones: {len(milestones)}
- Learned Patterns: {len(patterns)}
- Current Success Rate: {predictions.get('success_probability', 0):.1f}%

## KEY INSIGHTS
### Breakthrough Moments:
{chr(10).join([f"- {m['title']} ({m['timestamp']})" for m in insights.get('breakthrough_moments', [])])}

### Repeating Patterns:
{chr(10).join([f"- {p['pattern']} (used {p['frequency']} times)" for p in insights.get('repeating_patterns', [])])}

## FUTURE PREDICTIONS
### Success Probability: {predictions.get('success_probability', 0):.1f}%
### Next Capabilities: {', '.join(predictions.get('next_capabilities', [])[:3])}
### Timeline: {predictions.get('estimated_timeline', {}).get('next_milestone', 'Unknown')}

## RECOMMENDATIONS
{chr(10).join([f"- {r['description']}: {r['action']}" for r in recommendations[:3]])}

## SYSTEM EVOLUTION
The system has evolved from basic automation to advanced AI-driven capabilities.
Each milestone builds upon previous learnings, creating a compounding knowledge base.

**Next Phase: Focus on implementing recommendations and improving success metrics.**
"""
        
        # Speichere Bericht
        report_file = self.learning_dir / f"learning_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        
        print(f"Lern-Bericht generiert: {report_file}")
        return str(report_file)
    
    def run_learning_cycle(self) -> Dict[str, str]:
        """Führe kompletten Lern-Zyklus durch"""
        print("SYSTEM LEARNING ENGINE")
        print("="*60)
        print("Analysiere Meilensteine und generiere Lern-Erkenntnisse")
        
        # Generiere Lern-Bericht
        report_file = self.generate_learning_report()
        
        # Ergebnisse anzeigen
        print(f"\n**LERN-ZYKLES ABGESCHLOSSEN**")
        print(f"  Bericht: {report_file}")
        print(f"  Wissensbasis: .knowledge_base/system_learning_knowledge.json")
        
        # Zeige Key Insights
        insights = self.learning_data.get("insights", {})
        print(f"\n**KEY INSIGHTS:**")
        print(f"  Breakthrough Moments: {len(insights.get('breakthrough_moments', []))}")
        print(f"  Repeating Patterns: {len(insights.get('repeating_patterns', []))}")
        print(f"  Recommendations: {len(self.learning_data.get('recommendations', []))}")
        
        return {
            "learning_report": report_file,
            "knowledge_base": ".knowledge_base/system_learning_knowledge.json"
        }

def main():
    """Main Execution"""
    print("SYSTEM LEARNING ENGINE")
    print("="*60)
    print("Kontinuierliches Lernen aus Meilensteinen und Erfolgen")
    
    engine = SystemLearningEngine()
    results = engine.run_learning_cycle()
    
    print(f"\n**SYSTEM BEREIT FÜR KONTINUIERLICHE VERBESSERUNG**")
    print(f"Lern-Engine analysiert automatisch zukünftige Erfolge!")
    
    return results

if __name__ == "__main__":
    main()
