# Audit → Master Sommelier Bridge (Sketch)

## Goal
Audit findings (RLS gaps, schema drift, security scans) become improvement
proposals that flow through the swarm's validation pipeline — with the
Master Sommelier as reviewer, not executor.

## Current State
```
SupabaseAuditSystem ──→ AuditEvent (stored, logged)
SelfImprovingSwarm ──→ Observer.scan_for_opportunities() ──→ Analyst ──→ Proposer
                                                          ──→ Validator ──→ Executor ──→ Librarian
MasterSommelierAgent ──→ Q&A only (no proposal intake)
```

## Proposed Flow
```
AuditEvent ──→ AuditOpportunityAdapter ──→ Observer opportunities queue
                                                    │
                                                    ▼
                                          run_improvement_cycle()
                                                    │
                                          Proposer.generate_all()
                                                    │
                                          Validator.validate_proposal()
                                                    │
                                          MasterSommelier.review(proposal)  ← NEW
                                                    │
                                          Executor.execute_proposal()
                                                    │
                                          Librarian.document_improvement()
```

## Components

### 1. AuditOpportunityAdapter (new, ~60 lines)
Converts `AuditEvent` → swarm `Opportunity` format:
```python
# swarm/audit_bridge.py
class AuditOpportunityAdapter:
    def to_opportunity(self, event: AuditEvent) -> Opportunity:
        return Opportunity(
            id=f"audit_{event.id}",
            type=OpportunityType.SECURITY if event.category == AuditCategory.COMPLIANCE else OpportunityType.RELIABILITY,
            description=f"[{event.level.value}] {event.title}: {event.description}",
            source="audit_system",
            priority=self._map_priority(event.level),
            estimated_impact_minutes=self._estimate_impact(event),
        )
```

### 2. Sommelier Review Hook (minimal change in orchestrator)
In `run_improvement_cycle`, after validation passes and before execution:
```python
# Pseudo — insert between Phase 4 (VALIDATE) and Phase 5 (EXECUTE)
if proposal.risk_level == "high" or proposal.human_approval_required:
    sommelier_review = await self.sommelier.review_proposal(proposal)
    if not sommelier_review.approved:
        print(f"   ⏸️ Sommelier rejected: {sommelier_review.reason}")
        continue
```

### 3. MasterSommelierAgent.review_proposal() (new method)
Uses existing `handle_message` + project context to evaluate:
- Does this proposal align with project goals?
- Is the risk acceptable?
- Does it duplicate existing work?

## Seed Data (today's findings → opportunities)
| Audit Finding | Opportunity Type | Priority |
|---------------|-----------------|----------|
| 12 tables without RLS policies | SECURITY | high |
| 6 documented tables missing (404) | RELIABILITY | high |
| service_role-only key (no anon test) | SECURITY | medium |
| MarkovAnalyzer unused | OPTIMIZATION | low |
| CrewAI async constraint discovered | DOCUMENTATION | low |

## Implementation Order
1. `AuditOpportunityAdapter` + unit test
2. Wire into `ObserverAgent.scan_for_opportunities` (merge audit queue)
3. `MasterSommelierAgent.review_proposal` (read-only review)
4. Sommelier gate in orchestrator for high-risk proposals only

## Non-Goals
- Sommelier does NOT execute — only reviews/approves
- No new agent types — reuses existing swarm phases
- Audit events stay in Supabase; adapter is read-only
