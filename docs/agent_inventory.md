# Agent Inventory

**Generiert:** 2026-12-06T14:44:57.324855
**Quelle:** `scripts/agent_inventory.py` (Import-Graph-Analyse, kein Text-Matching)

## Summary

| Tier | Anzahl |
|------|--------|
| Core Swarm (verdrahtet) | 10 |
| Produktion (externe Nutzung) | 5 |
| Intern (nur von genutzten Agents) | 3 |
| Demo/Test-only | 6 |
| Verwaist (kein Importer) | 1 |

## Core Swarm (verdrahtet) (10)

| Agent | Datei | Zeilen | Klassen | Importer | Letzter Commit |
|-------|-------|--------|---------|----------|----------------|
| `analyst` | `swarm/agents/analyst.py` | 559 | AnalystAgent | `swarm/__init__.py`<br>`swarm/agents/__init__.py`<br>`swarm/agents/proposer.py`<br>`swarm/orchestrator.py` | - |
| `backoffice_bridge_agent` | `swarm/agents/backoffice_bridge_agent.py` | 584 | ServiceStatus, ServicePriority, ServiceType | `swarm/agents/__init__.py` | - |
| `executor` | `swarm/agents/executor.py` | 174 | ExecutorAgent | `swarm/__init__.py`<br>`swarm/agents/__init__.py`<br>`swarm/orchestrator.py` | - |
| `gamification_agent` | `swarm/agents/gamification_agent.py` | 647 | BadgeTier, Badge, UserGamificationProfile | `swarm/agents/__init__.py` | - |
| `leadership_level_agent` | `swarm/agents/leadership_level_agent.py` | 604 | LeadershipLevel, LevelRequirements, UserLeadershipProfile | `swarm/agents/__init__.py` | - |
| `learning_agent` | `swarm/agents/learning_agent.py` | 470 | LearningPhase, KnowledgeGap, ProjectSession | `swarm/__init__.py`<br>`swarm/orchestrator.py` | - |
| `librarian` | `swarm/agents/librarian.py` | 183 | LibrarianAgent | `swarm/__init__.py`<br>`swarm/agents/__init__.py`<br>`swarm/orchestrator.py` | - |
| `observer` | `swarm/agents/observer.py` | 579 | ObserverAgent | `swarm/__init__.py`<br>`swarm/agents/__init__.py`<br>`swarm/agents/analyst.py`<br>`swarm/agents/proposer.py`<br>+1 weitere | - |
| `proposer` | `swarm/agents/proposer.py` | 588 | ProposerAgent | `swarm/__init__.py`<br>`swarm/agents/__init__.py`<br>`swarm/orchestrator.py` | - |
| `validator` | `swarm/agents/validator.py` | 207 | ValidatorAgent | `swarm/__init__.py`<br>`swarm/agents/__init__.py`<br>`swarm/orchestrator.py` | - |

## Produktion (externe Nutzung) (5)

| Agent | Datei | Zeilen | Klassen | Importer | Letzter Commit |
|-------|-------|--------|---------|----------|----------------|
| `bayesian_confidence` | `swarm/agents/bayesian_confidence.py` | 484 | ConfidenceEvidence, BayesianModel, BayesianConfidenceEngine | `src/core/system_audit_orchestrator.py` | - |
| `cognitive_reasoning_agent` | `swarm/agents/cognitive_reasoning_agent.py` | 705 | ProblemType, SolutionStrategy, ProblemRecognition | `case_studies/ai_tools_case_studies.py`<br>`demo_applications/ai_tools_demo_app.py`<br>`fix_imports_runner.py`<br>`masterschool_learning_journey_accelerator.py`<br>+11 weitere | - |
| `study_orchestrator_bridge` | `swarm/agents/study_orchestrator_bridge.py` | 548 | StudyOrchestratorBridge, SelfImprovingSwarmWithStudy | `bots/telegram_sommelier_v2.py` | - |
| `supabase_audit_system` | `swarm/agents/supabase_audit_system.py` | 872 | AuditLevel, AuditCategory, AuditStatus | `scripts/supabase_potential_analyzer.py`<br>`sommelier_banking_framework_analysis.py` | - |
| `supabase_cognitive_integration` | `swarm/agents/supabase_cognitive_integration.py` | 561 | SupabaseCognitiveIntegration, SupabaseEnhancedCognitiveAgent | `scripts/supabase_potential_analyzer.py`<br>`swarm/agents/supabase_audit_system.py` | - |

## Intern (nur von genutzten Agents) (3)

| Agent | Datei | Zeilen | Klassen | Importer | Letzter Commit |
|-------|-------|--------|---------|----------|----------------|
| `enhanced_study_engine` | `swarm/agents/enhanced_study_engine.py` | 777 | SkillLevel, AgentSkill, AgentSkillProfile | `swarm/agents/study_orchestrator_bridge.py` | - |
| `knowledge_connector` | `swarm/agents/knowledge_connector.py` | 336 | KnowledgeSource, KnowledgeSourceConnector | `swarm/agents/learning_agent.py` | - |
| `study_engine` | `swarm/agents/study_engine.py` | 733 | TeachableCategory, TeachableMoment, CurriculumModule | `swarm/agents/enhanced_study_engine.py`<br>`swarm/agents/study_orchestrator_bridge.py` | - |

## Demo/Test-only (6)

| Agent | Datei | Zeilen | Klassen | Importer | Letzter Commit |
|-------|-------|--------|---------|----------|----------------|
| `demo_evolution` | `swarm/agents/demo_evolution.py` | 210 | - | `comprehensive_system_check.py` | - |
| `evolutionary_lab` | `swarm/agents/evolutionary_lab.py` | 477 | EvolutionStage, AgentGenome, EvolutionTrial | `swarm/agents/demo_evolution.py`<br>`test_evolutionary_model_optimization.py` | - |
| `predictive_assistance_agent` | `swarm/agents/predictive_assistance_agent.py` | 651 | PredictionType, PredictionConfidence, ActionType | `case_studies/ai_tools_case_studies.py`<br>`demo_applications/ai_tools_demo_app.py` | - |
| `real_time_collaboration_agent` | `swarm/agents/real_time_collaboration_agent.py` | 473 | CollaborationType, CollaborationStatus, CollaborationSession | `case_studies/ai_tools_case_studies.py`<br>`demo_applications/ai_tools_demo_app.py` | - |
| `ui_integration_agent` | `swarm/agents/ui_integration_agent.py` | 363 | UIIntegrationAgent | `swarm/agents/demo_evolution.py`<br>`swarm/agents/evolutionary_lab.py`<br>`test_agent_integration.py` | - |
| `validator_agent` | `swarm/agents/validator_agent.py` | 442 | ValidatorAgent | `scripts/test_validator_supabase.py`<br>`test_enhanced_validator.py` | - |

## Verwaist (kein Importer) (1)

| Agent | Datei | Zeilen | Klassen | Importer | Letzter Commit |
|-------|-------|--------|---------|----------|----------------|
| `system_concept_analyzer` | `swarm/agents/system_concept_analyzer.py` | 437 | ConceptOccurrence, SystemConcept, ImprovementOpportunity | - | - |
