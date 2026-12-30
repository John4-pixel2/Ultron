# AQUAL Swarm Framework - Shared Context & Masterplan

This document serves as the persistent memory for the AQUAL Swarm project. It tracks our strategic goals, architectural decisions, and completed evolutionary steps.

## Last Updated: 2023-10-27

### Current High-Level Mission
To transform `PythonProject10` into a well-organized, fully functional, and documented "Banking App" showcase, using the AQUAL Swarm Framework to drive its development and improvement.

---

## Masterplan

### Phase 0: System Hardening & Validation (Completed)
- **Goal:** Prove, with 100% certainty, that our safety and self-healing mechanisms are fully functional.
- **Outcome:** **SUCCESS.**
- **Key Actions:**
    1.  **Discovered Existing Tools:** Identified and integrated the project's own standardized test runner (`src/utils/test_runner.py`) into the `Supervisor`, replacing the primitive implementation.
    2.  **Conducted Live Fire Drill:**
        - Created a temporary target file and a corresponding "tripwire" test.
        - Injected a temporary "malicious" change into the `Supervisor` to make it break the code.
        - Executed the `Supervisor` and **verified** that it correctly detected the test failure, reverted the breaking change, and logged the event, proving the self-healing loop is 100% functional.

### Phase 1: Resurrection (The MVP) - *In Progress*
- **Goal:** Bring the dormant banking application to life, protected by our validated safety net.
- **Key Actions:**
    1.  **Discover & Analyze All Components:** Ingested and understood the roles of `manage_accounts.py`, `chatbot_manager.py`, and the HTML templates. **(Done)**
    2.  **Re-create the Web Server:** Implemented a functional Flask web server (`src/web_server.py`) to serve the UI and handle basic logic. **(Done)**
    3.  **Activate Core Loop:** Implemented login, session management, and role-based dashboards. **(Done)**
    4.  **Next Step:** Activate the AI chatbot endpoint.

### Phase 2: Self-Improvement (Deploy the Swarm) - *Pending*
- **Goal:** Turn the AQUAL Swarm loose on the now-functional application to analyze and improve it autonomously.

### Phase 3: Strategic Enhancement - *Pending*
- **Goal:** Evolve the application with major new features based on high-level goals from the Manager.

---

## Key Architectural Decisions

- **Web Framework:** **Flask** was chosen for the MVP due to its simplicity, clarity, and extensibility, which provides a clear, learnable codebase for the AQUAL Swarm.
- **Shared Memory:** This file, `aqual_context.md`, serves as our persistent "Share with AI" mechanism.
- **Safety:** All autonomous operations will be preceded by a health check and a backup, and all modifications are validated by the test suite.
