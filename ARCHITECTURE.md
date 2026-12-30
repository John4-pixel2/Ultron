# AQUAL Architecture: The Self-Evolving Banking Platform

**Status:** Active | **Phase:** 3 (Strategic Expansion)

## 1. System Overview

AQUAL (Autonomous Quality-driven Universal Learner) is not just a banking application; it is a **self-healing, self-improving software ecosystem**. Unlike traditional projects where developers manually fix issues, AQUAL employs a team of AI agents to monitor, plan, and execute code improvements autonomously.

The system operates on a continuous loop: **Monitor -> Detect -> Plan -> Fix -> Verify -> Learn**.

## 2. Core Architecture

The system is composed of five interacting layers:

### Layer 1: The Nervous System (Monitoring)
*   **`SupervisorLoop` (`src/ai/enhanced_supervisor_loop.py`)**: The heartbeat of the system. It runs continuously, executing analysis tools every 60 seconds.
*   **`ComplexityAnalyzer` (`tools/complexity_analyzer.py`)**: Scans the codebase for functions with high Cyclomatic Complexity (> 20).
*   **`CodeDuplicationDetector` (`tools/code_duplication_detector.py`)**: Scans for identical files and similar functions.

### Layer 2: The Immune System (Response)
*   **`AutoRefactorer` (`src/ai/auto_refactorer.py`)**: Triggered by the Supervisor when issues are detected. It acts as the bridge between the raw metrics and the intelligent agents.
*   **`SmartHealer` (`src/ai/smart_healer.py`)**: A resilience layer that wraps all AI operations. It prevents the system from hanging by handling timeouts, API errors, and missing dependencies gracefully.

### Layer 3: The Workforce (Execution)
*   **`Konstrukteur` (`src/ai/konstrukteur.py`)**: The "Builder" agent. It manages the lifecycle of a code change:
    1.  Creates a secure **Sandbox** (`.sandbox/`).
    2.  Orchestrates the AI agents to generate fixes.
    3.  Validates the generated code (Syntax Check).
    4.  Runs tests in the sandbox.
    5.  Promotes successful changes to the main project.

### Layer 4: The Intelligence (AI Agents)
*   **`AgentFactory` (`src/ai/agent_factory.py`)**: Manages connections to LLMs (Groq, Qwen) and instantiates agents.
*   **`TriageAgent` (`src/ai/triage_agent.py`)**: The "Planner". Receives a high-level goal (e.g., "Refactor this function") and breaks it down into concrete, step-by-step instructions.
*   **`DeveloperAI` (`src/ai/developer_ai.py`)**: The "Coder". Receives a single instruction and writes the actual Python code to implement it.

### Layer 5: The Memory (Knowledge)
*   **`KnowledgeManager` (`src/ai/knowledge/knowledge_manager.py`)**: Stores successful fixes and patterns in `knowledge_base.json`. This allows the system to "remember" how it solved problems, preventing regression.

## 3. The Autonomous Loop (Data Flow)

1.  **Monitor:** `SupervisorLoop` runs `ComplexityAnalyzer`.
2.  **Detect:** Analyzer reports `complex_function_for_testing` has score 23 (Threshold: 20).
3.  **Trigger:** Supervisor calls `AutoRefactorer`.
4.  **Plan:** `AutoRefactorer` calls `Konstrukteur`, which calls `TriageAgent`.
5.  **Think:** `TriageAgent` uses Groq API to create a refactoring plan.
6.  **Act:** `Konstrukteur` calls `DeveloperAI` to rewrite the code in the `.sandbox`.
7.  **Verify:** `Konstrukteur` runs tests. If pass -> Copy to `src/`.
8.  **Learn:** `KnowledgeManager` records the fix.
9.  **Resolve:** Next Supervisor cycle sees complexity < 20. System is healthy.

## 4. Technology Stack

*   **Language:** Python 3.13
*   **AI Core:** Groq API (Llama 3 70B)
*   **Database:** Supabase (PostgreSQL)
*   **Analysis:** Python `ast` module (Static Analysis)
*   **Testing:** `pytest`
*   **Visualization:** Streamlit (`start_dashboard.py`)

## 5. Directory Structure

```
src/
├── ai/                 # AI Agents and Logic
│   ├── agents/         # Specialized Agent Implementations
│   ├── knowledge/      # Knowledge Base Manager
│   ├── supervisor_loop.py
│   ├── konstrukteur.py
│   └── ...
├── core/               # Core Banking Logic
├── tools/              # Analysis Tools (Complexity, Duplication)
└── experiments/        # Sandbox for new features
```
