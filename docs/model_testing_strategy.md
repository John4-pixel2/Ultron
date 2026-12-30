# Model Testing Strategy for Master Sommelier

## Test-Philosophie

**Ziel:** Systematische Evaluation aller verfügbaren Modelle für optimale Einsatz-Entscheidungen

**Ansatz:** Multi-dimensionales Testing - nicht nur Qualität, sondern auch Geschwindigkeit, Kosten und Zuverlässigkeit

## Test-Strategien

### 1. Sequential Testing (Baseline)
**Wann:** Initialer Baseline-Test
**Wie:** Jedes Modell einzeln gegen Standard-Tasks
**Zweck:** Grundlegende Performance-Metriken sammeln

**Vorteile:**
- Klare Vergleichbarkeit
- Einfach zu implementieren
- Gute Baseline für spätere Tests

**Nachteile:**
- Langsam (nicht parallel)
- Keine Synergie-Effekte
- Keine Mixture-of-Experts Evaluation

### 2. Parallel Testing (Performance)
**Wann:** Speed- und Latenz-Vergleiche
**Wie:** Alle Modelle gleichzeitig gegen gleiche Tasks
**Zweck:** Geschwindigkeit und Throughput messen

**Vorteile:**
- Schnelle Ergebnisse
- Direkter Vergleich
- Realistische Last-Tests

**Nachteile:**
- Hoher Ressourcen-Verbrauch
- Rate-Limit-Risiko
- Komplexere Implementierung

### 3. Mixture-of-Experts Testing (Synergie)
**Wann:** Optimale Kombination finden
**Wie:** Verschiedene Modelle für verschiedene Sub-Tasks
**Zweck:** Beste Kombination für komplexe Workflows

**Vorteile:**
- Maximale Qualität
- Kosten-Optimierung
- Spezialisierte Modelle für spezialisierte Tasks

**Nachteile:**
- Komplexe Koordination
- Höhere Latenz
- Schwieriger zu debuggen

### 4. A/B Testing (Production)
**Wann:** Live-Production-Tests
**Wie:** Zwei Modelle parallel im echten Einsatz
**Zweck:** Real-World Performance validieren

**Vorteile:**
- Realistische Bedingungen
- Direkter User-Feedback
- Production-Validierung

**Nachteile:**
- Risiko im Production
- Komplexe Monitoring
- Rollback erforderlich

## Empfohlene Test-Strategie

### Phase 1: Sequential Baseline (Woche 1)
**Ziel:** Grundlegende Performance-Metriken für alle Modelle

**Test-Kategorien:**

#### A. Code-Generation Tests
**Modelle:** Qwen3 Coder, Nex-N2-Pro, Llama 3.3 70B, Poolside Laguna M.1

**Tasks:**
1. **Simple Refactoring**
   - Input: 100 Zeilen Code mit 3 Bugs
   - Expected: Bug-fixes + Code-Style-Verbesserung
   - Metrics: Success Rate, Code Quality, Token Usage

2. **Feature Implementation**
   - Input: Feature-Spec + Existing Code
   - Expected: Neue Funktion integriert
   - Metrics: Integration Quality, Test Coverage, Token Usage

3. **Complex Architecture**
   - Input: System-Architektur-Dokument
   - Expected: Komplette Implementierung
   - Metrics: Architecture Adherence, Completeness, Token Usage

#### B. Strategic Planning Tests
**Modelle:** Nex-N2-Pro, Nemotron 120B, Llama 3.3 70B, Qwen3-Next 80B

**Tasks:**
1. **Conflict Analysis**
   - Input: 3 Roadmap-Dokumente
   - Expected: Liste von Konflikten
   - Metrics: Conflict Detection Rate, Relevance, Token Usage

2. **Architecture Planning**
   - Input: Projekt-Anforderungen
   - Expected: Detaillierter Architektur-Plan
   - Metrics: Plan Quality, Feasibility, Token Usage

3. **Roadmap Creation**
   - Input: Vision + Constraints
   - Expected: Detaillierter Roadmap
   - Metrics: Roadmap Completeness, Timeline Realism, Token Usage

#### C. Speed Tests
**Modelle:** Llama 3.1 8B Instant, Liquid LFM 1.2B, GLM-4.5 Air, GPT-OSS 20B

**Tasks:**
1. **Classification**
   - Input: 1000 Texte
   - Expected: Kategorisierung
   - Metrics: Accuracy, Latency, Throughput, Cost per Request

2. **Triage**
   - Input: 100 Tickets
   - Expected: Priorisierung
   - Metrics: Priority Accuracy, Latency, Throughput

3. **Quick Response**
   - Input: 100 einfache Fragen
   - Expected: Kurze Antworten
   - Metrics: Response Quality, Latency, Throughput

#### D. Complex Reasoning Tests
**Modelle:** Nex-N2-Pro, Nemotron 120B, GPT-4.1, GPT-4o

**Tasks:**
1. **Multi-step Reasoning**
   - Input: Komplexes Problem mit 5 Schritten
   - Expected: Schrittweise Lösung
   - Metrics: Reasoning Accuracy, Coherence, Token Usage

2. **Long-horizon Planning**
   - Input: 6-Monats-Projekt
   - Expected: Detaillierter Plan
   - Metrics: Plan Quality, Completeness, Token Usage

3. **Cross-domain Analysis**
   - Input: Multi-domain Problem
   - Expected: Integrierte Lösung
   - Metrics: Integration Quality, Insight Depth, Token Usage

### Phase 2: Parallel Performance (Woche 2)
**Ziel:** Geschwindigkeit und Throughput vergleichen

**Test-Szenario:**
- Alle Modelle gleichzeitig gegen gleiche Tasks
- Load-Testing mit 10, 50, 100 gleichzeitigen Requests
- Latency-Messung unter Last
- Rate-Limit-Erkennung

**Metriken:**
- Average Latency
- P95/P99 Latency
- Throughput (requests/second)
- Error Rate under Load
- Cost per 1000 Requests

### Phase 3: Mixture-of-Experts (Woche 3)
**Ziel:** Optimale Kombinationen finden

**Test-Szenarien:**

#### Scenario A: Code-Workflow
- **Triage**: Llama 3.1 8B Instant (speed)
- **Analysis**: Llama 3.3 70B (balanced)
- **Implementation**: Qwen3 Coder (specialized)
- **Review**: Nex-N2-Pro (quality)

#### Scenario B: Strategic-Workflow
- **Research**: Qwen3-Next 80B (balanced)
- **Planning**: Nex-N2-Pro (agentic)
- **Validation**: Nemotron 120B (reasoning)
- **Documentation**: Llama 3.3 70B (balanced)

#### Scenario C: Speed-Workflow
- **Classification**: Liquid LFM 1.2B (ultra-fast)
- **Routing**: GLM-4.5 Air (fast)
- **Execution**: Llama 3.1 8B Instant (speed)
- **Validation**: Llama 3.3 70B (quality)

**Metriken:**
- End-to-End Quality
- Total Token Cost
- Total Latency
- Cost per Quality Unit
- Success Rate

### Phase 4: A/B Production (Woche 4)
**Ziel:** Real-World Validation

**Test-Szenario:**
- 50% Traffic zu Modell A
- 50% Traffic zu Modell B
- Real-World Tasks
- User-Feedback

**Metriken:**
- User Satisfaction
- Task Success Rate
- Real-World Latency
- Production Cost
- Error Rate

## Erfolgs-Metriken

### Qualitäts-Metriken
- **Success Rate**: % der erfolgreich gelösten Tasks
- **Quality Score**: 1-10 Rating durch menschliche Evaluierung
- **Relevance**: Relevanz der Antwort auf die Frage
- **Completeness**: Vollständigkeit der Antwort
- **Accuracy**: Korrektheit der Antwort

### Performance-Metriken
- **Latency**: Zeit bis zur Antwort (ms)
- **Throughput**: Requests pro Sekunde
- **Token Efficiency**: Qualität pro Token
- **Cost per Quality Unit**: Kosten pro Qualitätseinheit

### Zuverlässigkeits-Metriken
- **Error Rate**: % der fehlgeschlagenen Requests
- **Consistency**: Konsistenz über mehrere Runs
- **Rate-Limit Resilience**: Verhalten bei Rate Limits
- **Fallback Success**: Erfolg bei Fallback-Modellen

### Kosten-Metriken
- **Cost per Request**: Kosten pro Request
- **Cost per 1000 Tokens**: Kosten pro 1000 Tokens
- **Monthly Cost Projection**: Geschätzte monatliche Kosten
- **Cost-Benefit Ratio**: Kosten vs. Nutzen

## Implementierungs-Plan

### Step 1: Test-Framework erstellen
```python
# tests/model_performance_test.py
class ModelPerformanceTest:
    def __init__(self):
        self.cost_tracker = get_cost_tracking_service()
        self.models = self._load_available_models()
        self.tasks = self._load_test_tasks()
        self.results = []
    
    def run_sequential_tests(self):
        """Phase 1: Sequential Baseline"""
        for model in self.models:
            for task in self.tasks:
                result = self._test_model(model, task)
                self.results.append(result)
                self._record_cost(model, task, result)
    
    def run_parallel_tests(self):
        """Phase 2: Parallel Performance"""
        import asyncio
        
        async def test_all_models(task):
            tasks = [self._test_model_async(model, task) for model in self.models]
            return await asyncio.gather(*tasks)
        
        for task in self.tasks:
            parallel_results = asyncio.run(test_all_models(task))
            self.results.extend(parallel_results)
    
    def run_mixture_tests(self):
        """Phase 3: Mixture-of-Experts"""
        workflows = self._define_workflows()
        
        for workflow in workflows:
            result = self._test_workflow(workflow)
            self.results.append(result)
    
    def _test_model(self, model, task):
        """Test einzelnes Modell gegen Task"""
        start_time = time.time()
        
        try:
            response = self._call_model(model, task)
            quality = self._evaluate_quality(response, task)
            latency = time.time() - start_time
            tokens = self._count_tokens(response)
            
            return {
                "model": model,
                "task": task["id"],
                "success": True,
                "quality": quality,
                "latency": latency,
                "tokens": tokens,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            return {
                "model": model,
                "task": task["id"],
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
```

### Step 2: Test-Tasks definieren
```python
# tests/test_tasks.py
TEST_TASKS = {
    "code_generation": [
        {
            "id": "simple_refactoring",
            "type": "code",
            "input": "Code mit 3 Bugs",
            "expected": "Bug-fixes + Style-Verbesserung",
            "complexity": "low"
        },
        {
            "id": "feature_implementation",
            "type": "code",
            "input": "Feature-Spec + Code",
            "expected": "Neue Funktion integriert",
            "complexity": "medium"
        },
        {
            "id": "complex_architecture",
            "type": "code",
            "input": "Architektur-Dokument",
            "expected": "Komplette Implementierung",
            "complexity": "high"
        }
    ],
    "strategic_planning": [
        {
            "id": "conflict_analysis",
            "type": "planning",
            "input": "3 Roadmap-Dokumente",
            "expected": "Liste von Konflikten",
            "complexity": "medium"
        },
        {
            "id": "architecture_planning",
            "type": "planning",
            "input": "Projekt-Anforderungen",
            "expected": "Architektur-Plan",
            "complexity": "high"
        }
    ],
    "speed_tests": [
        {
            "id": "classification",
            "type": "speed",
            "input": "1000 Texte",
            "expected": "Kategorisierung",
            "complexity": "low"
        },
        {
            "id": "triage",
            "type": "speed",
            "input": "100 Tickets",
            "expected": "Priorisierung",
            "complexity": "low"
        }
    ],
    "complex_reasoning": [
        {
            "id": "multi_step_reasoning",
            "type": "reasoning",
            "input": "Komplexes Problem",
            "expected": "Schrittweise Lösung",
            "complexity": "high"
        }
    ]
}
```

### Step 3: Evaluation-Funktionen
```python
# tests/evaluation.py
class ModelEvaluator:
    def evaluate_quality(self, response, task):
        """Qualitäts-Evaluation"""
        scores = {
            "success_rate": self._check_success(response, task),
            "relevance": self._check_relevance(response, task),
            "completeness": self._check_completeness(response, task),
            "accuracy": self._check_accuracy(response, task)
        }
        
        return {
            "overall": sum(scores.values()) / len(scores),
            "breakdown": scores
        }
    
    def calculate_cost_benefit(self, results):
        """Kosten-Nutzen-Analyse"""
        for result in results:
            result["cost_per_quality"] = result["cost"] / result["quality"]
            result["quality_per_token"] = result["quality"] / result["tokens"]
        
        return results
```

### Step 4: Dashboard für Ergebnisse
```python
# tests/results_dashboard.py
class ResultsDashboard:
    def generate_report(self, results):
        """Generiert Test-Bericht"""
        report = {
            "summary": self._generate_summary(results),
            "model_comparison": self._compare_models(results),
            "task_analysis": self._analyze_tasks(results),
            "recommendations": self._generate_recommendations(results)
        }
        
        return report
    
    def _generate_recommendations(self, results):
        """Generiert Einsatz-Empfehlungen"""
        recommendations = []
        
        # Best model for each task type
        for task_type in ["code", "planning", "speed", "reasoning"]:
            best_model = self._find_best_model(results, task_type)
            recommendations.append({
                "task_type": task_type,
                "recommended_model": best_model,
                "reason": f"Höchste Qualität für {task_type}"
            })
        
        # Cost-effective alternatives
        cost_effective = self._find_cost_effective(results)
        recommendations.append({
            "type": "cost_optimization",
            "recommended_models": cost_effective,
            "reason": "Beste Kosten-Nutzen-Relation"
        })
        
        return recommendations
```

## Empfehlung für Master Sommelier

### Sofort (Diese Woche)
1. **Sequential Baseline** für alle Modelle
2. **Code-Generation Tests** (Qwen3 Coder vs Nex-N2-Pro vs Llama 3.3 70B)
3. **Strategic Planning Tests** (Nex-N2-Pro vs Nemotron 120B vs Llama 3.3 70B)
4. **Speed Tests** (Llama 3.1 8B Instant vs Liquid LFM 1.2B vs GLM-4.5 Air)

### Kurzfristig (Nächste Woche)
1. **Parallel Performance Tests** für Top-3 Modelle pro Kategorie
2. **Load-Testing** mit 10/50/100 gleichzeitigen Requests
3. **Rate-Limit Analysis** für alle Provider

### Mittelfristig (In 2 Wochen)
1. **Mixture-of-Experts Tests** für definierte Workflows
2. **Cost-Benefit Analysis** für alle Kombinationen
3. **Dynamic Model Selection** Prototyp

### Langfristig (In 1 Monat)
1. **A/B Production Tests** für Top-2 Modelle
2. **Real-World Validation** mit echten Tasks
3. **Automated Model Selection** in Production

## Zusammenfassung

**Test-Strategie:**
- **Phase 1**: Sequential Baseline (Woche 1)
- **Phase 2**: Parallel Performance (Woche 2)
- **Phase 3**: Mixture-of-Experts (Woche 3)
- **Phase 4**: A/B Production (Woche 4)

**Empfehlung:**
- Start mit Sequential Tests für Baseline
- Parallel Tests für Performance-Vergleich
- Mixture-of-Experts für optimale Kombinationen
- A/B Tests für Production-Validierung

**Metriken:**
- Quality (Success Rate, Relevance, Completeness, Accuracy)
- Performance (Latency, Throughput, Token Efficiency)
- Reliability (Error Rate, Consistency, Rate-Limit Resilience)
- Cost (Cost per Request, Cost per Quality Unit, Monthly Projection)

**Nächster Schritt:**
Test-Framework implementieren und Sequential Baseline Tests starten.
