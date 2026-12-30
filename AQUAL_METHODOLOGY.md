# The AQUAL Methodology

This document outlines the AQUAL (Agentic Quality, Understanding, and Learning) methodology, our core framework for developing and maintaining this intelligent, autonomous software engineering system.

## Core Formula

**AQUAL-Lösung + AQUAL-Test + AQUAL-Build + AQUAL-Debug + AQUAL-Implement + AQUAL-Healthcheck + AQUAL-Workflow + AQUAL Roadmap = AQUAL-Qualität**

## Core Principles

1.  **AQUAL-Lösung (Solution):**
    *   **Principle:** Solutions must be architecturally sound, not just quick fixes.
    *   **Example:** Decoupling `AgentType` into its own file (`agent_types.py`) to prevent circular dependencies, rather than just reordering imports.

2.  **AQUAL-Test (Test):**
    *   **Principle:** Tests must be robust, isolated, and prove the correctness of a component without relying on external systems.
    *   **Example:** Using `@patch` in `test_knowledge_base.py` to mock the database client and model loader, preventing test hangs.

3.  **AQUAL-Debug (Debug):**
    *   **Principle:** The system must be transparent. Processes should not be "black boxes."
    *   **Example:** The "glass box" streaming executor in `supervisor.py` that shows real-time output from subprocesses. The interactive debugging menu is another key example.

4.  **AQUAL-Implement (Implement):**
    *   **Principle:** Code implementations should be clean, definitive, and complete. Avoid temporary patches in favor of full, correct file replacements.

5.  **AQUAL-Healthcheck (Healthcheck):**
    *   **Principle:** Critical components must be self-verifying and runnable in isolation.
    *   **Example:** The `if __name__ == '__main__':` block in `grok_interface.py` that performs a standalone health check.

6.  **AQUAL-Workflow & Roadmap (Workflow):**
    *   **Principle:** The system's operation must be goal-oriented, not just a series of loops.
    *   **Example:** The `Supervisor` reading its primary mission from the `evolution_roadmap.json` at the start of each cycle.

7.  **AQUAL-Design-Review (New):**
    *   **Principle:** All implementation plans must be reviewed for quality, efficiency, and adherence to AQUAL principles before execution.
    *   **Example:** A `DesignReviewerAgent` validates the plan created by the `Architect` to ensure it is a sound and high-quality approach.

8. **AQUAL-Success-Tracker (Learning & Propagation):**
    *   **Principle:** The system must learn from its successes and failures and propagate that knowledge to all relevant components.
    *   **Example:** The `Supervisor` discovering the currently operational model from the `GrokAPIClient` and injecting that information into the `DeveloperAI`'s prompt.

9. **AQUAL-Audit (Proactive Improvement) (New):**
    *   **Principle:** The system must proactively audit its own codebase for technical debt, "code smells," and violations of AQUAL principles.
    *   **Example:** A `CodeAuditorAgent` scans a module, identifies a violation of the Single Responsibility Principle, and creates a new refactoring task on the `evolution_roadmap.json`.

10. **AQUAL-Resilience (Fallback) (New):**
    *   **Principle:** Core components must have a defined fallback behavior. If a tool (like the Code Auditor) fails, the system should log the failure and proceed with a safe default, rather than crashing.
    *   **Example:** The `CodeAuditorAgent` returns a `{"status": "AUDIT_FAILED"}` message instead of crashing, allowing the `Supervisor` to handle the failure gracefully.

11. **AQUAL-Meta-Reflection (Self-Correction) (New):**
    *   **Principle:** The system must be able to audit its own components. If a core agent (like the Auditor or Reviewer) crashes or fails its health check, it must be treated as a high-priority internal bug, and a task must be generated to fix the agent itself.
    *   **Example:** If the `Supervisor` receives an `AUDIT_FAILED` status, it should create a new `CRITICAL` priority task on the roadmap to fix the `code_auditor_agent.py` file.

12. w**AQUAL-Success-Tracker (Learning & Propagation):**
    *   **Principle:** The system must learn from its successes and failures and propagate that knowledge to all relevant components.
    *   **Example:** The `Supervisor` discovering the currently operational model from the `GrokAPIClient` and injecting that information into the `DeveloperAI`'s prompt.

## Standard AQUAL-Task Structure

All future development tasks should follow this structure:

*   **Task:** Build [feature, e.g., secure login].
*   **Process:** Iterate 3x.
*   **Validation:** Test each output for bugs, security vulnerabilities, and adherence to the AQUAL principles.
*   **Logging:** Log all effort, successes, and failures in the AQUAL-Success-Tracker.

## AQUAL-Prompting Framework (New)

To prevent "AI bug doom loops" and ensure high-quality output, all generative tasks must follow this structured prompt template.

*   **[Task]:** A clear, concise statement of the feature to be built and the "why" behind it.
    *   *Example: Build progress tracking for a dog training app to incentivize user retention.*
*   **[User Journey]:** An explicit, step-by-step flow of the user's interaction with the feature.
    *   *Example: User completes task → Show congrats screen → Go to progress page with completed task and next steps.*
*   **[Technology]:** Specific APIs, libraries, or tools that must be used.
    *   *Example: Store progress in Supabase tied to the user account.*
*   **[Design Direction]:** Specific UI/UX details, colors, fonts, or animations.
    *   *Example: Use button colors for the progress bar, animate with easing.*

### Integration

A `PromptGeneratorAgent` is responsible for taking high-level goals and converting them into this structured format before they are passed to builder agents like the `DeveloperAI`.
