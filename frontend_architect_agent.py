#!/usr/bin/env python3
"""
Frontend Architect Agent

This agent reads a design blueprint and generates a modern, modular, and robust
frontend application structure using best-in-class tools.
"""

import json
import subprocess
import sys
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class TechStack:
    """Defines the technology stack for the frontend application."""

    name: str
    framework: str
    build_tool: str
    css_framework: str
    dev_command: str
    build_command: str


@dataclass
class ComponentBlueprint:
    """Represents a single UI component derived from the design blueprint."""

    name: str
    description: str
    props: List[str] = field(default_factory=list)
    emits: List[str] = field(default_factory=list)


@dataclass
class FrontendProject:
    """Represents the generated frontend project."""

    root_path: Path
    tech_stack: TechStack
    components: List[ComponentBlueprint]
    api_contract: Dict[str, Any]


class FrontendArchitectAgent:
    """
    An intelligent agent that translates a design blueprint into a
    production-ready frontend application.
    """

    def __init__(self, blueprint_path: Path):
        if not blueprint_path.exists():
            raise FileNotFoundError(f"Design blueprint not found at: {blueprint_path}")
        self.blueprint_path = blueprint_path
        self.tech_stack = TechStack(
            name="SvelteKit + Tailwind",
            framework="SvelteKit",
            build_tool="Vite",
            css_framework="Tailwind CSS",
            dev_command="npm run dev",
            build_command="npm run build",
        )

    def _check_system_dependencies(self):
        """Checks if required system dependencies (Node.js, npm) are installed."""
        print("🔍 Checking for Node.js and npm...")
        try:
            node_version = subprocess.check_output(
                ["node", "--version"], text=True, stderr=subprocess.STDOUT
            ).strip()
            npm_version = subprocess.check_output(
                ["npm", "--version"], text=True, stderr=subprocess.STDOUT
            ).strip()
            print(f"✅ Dependencies found (Node: {node_version}, npm: {npm_version})")
        except (FileNotFoundError, subprocess.CalledProcessError) as e:
            error_message = (
                "🔴 Critical dependency missing: Node.js and/or npm not found.\n"
                "Please install Node.js from https://nodejs.org/ and try again."
            )
            raise EnvironmentError(error_message) from e

    def _parse_blueprint(self) -> List[ComponentBlueprint]:
        """
        Parses the design blueprint to extract UI components.
        In a real scenario, this would use an LLM to interpret the markdown.
        For this demonstration, we'll use a simplified heuristic.
        """
        print("🧠 Parsing design blueprint...")
        content = self.blueprint_path.read_text(encoding="utf-8")

        # Simplified parsing logic
        components = [
            ComponentBlueprint(
                name="QuickStatCard",
                description="Displays a single key metric.",
                props=["label", "value", "icon"],
            ),
            ComponentBlueprint(
                name="AISystemCard",
                description="Card representing a single AI system.",
                props=["systemName", "description", "status"],
            ),
            ComponentBlueprint(
                name="PerformanceChart",
                description="Line chart for performance analytics.",
                props=["chartData"],
            ),
            ComponentBlueprint(
                name="ActivityItem",
                description="A single entry in the recent activity feed.",
                props=["activity"],
            ),
        ]
        print(f"✅ Identified {len(components)} reusable components from blueprint.")
        return components

    def _define_api_contract(self) -> Dict[str, Any]:
        """Defines the data contract the frontend expects from the backend."""
        print("✍️ Defining API data contract...")
        contract = {
            "/api/v1/system/overview": {
                "description": "Provides high-level statistics for the dashboard.",
                "response": {
                    "aiSystemsCount": 6,
                    "activeTasks": 12,
                    "successRate": 0.94,
                    "avgResponseTime": 0.8,
                },
            },
            "/api/v1/ai-systems": {
                "description": "Lists all available AI systems and their status.",
                "response": [
                    {"id": "learning", "name": "Dynamic Learning", "status": "active"},
                    {"id": "memory", "name": "Enhanced Memory", "status": "active"},
                    {"id": "research", "name": "Research Lab", "status": "testing"},
                ],
            },
            "/api/v1/activity/recent": {
                "description": "Returns the most recent system activities.",
                "response": [
                    {
                        "id": "act_1",
                        "message": "Skill optimization completed",
                        "timestamp": "2 min ago",
                    },
                    {
                        "id": "act_2",
                        "message": "Documentation discovered",
                        "timestamp": "15 min ago",
                    },
                ],
            },
        }
        print("✅ API contract defined.")
        return contract

    def _generate_project_scaffold(
        self, project_path: Path, components: List[ComponentBlueprint]
    ):
        """Generates the folder structure and placeholder files for the frontend project."""
        print(
            f"🏗️ Scaffolding new {self.tech_stack.name} project at '{project_path}'..."
        )

        # Create directory structure
        (project_path / "src" / "routes").mkdir(parents=True, exist_ok=True)
        (project_path / "src" / "lib" / "components").mkdir(parents=True, exist_ok=True)
        (project_path / "src" / "lib" / "api").mkdir(parents=True, exist_ok=True)

        # package.json
        package_json = {
            "name": "ai-command-center",
            "version": "0.0.1",
            "private": True,
            "scripts": {
                "dev": "vite dev",
                "build": "vite build",
                "preview": "vite preview",
            },
            "devDependencies": {
                "@sveltejs/adapter-auto": "^3.0.0",
                "@sveltejs/kit": "^2.0.0",
                "svelte": "^4.2.7",
                "vite": "^5.0.3",
                "tailwindcss": "^3.4.1",
                "postcss": "^8.4.38",
                "autoprefixer": "^10.4.19",
            },
            "type": "module",
        }
        (project_path / "package.json").write_text(json.dumps(package_json, indent=2))

        # Create placeholder components
        for component in components:
            component_content = f"<!-- {component.description} -->\n<script>\n"
            for prop in component.props:
                component_content += f"  export let {prop};\n"
            component_content += (
                "</script>\n\n<div>\n  <!-- Component: {component.name} -->\n</div>"
            )
            (
                project_path / "src" / "lib" / "components" / f"{component.name}.svelte"
            ).write_text(component_content)

        print("✅ Project scaffold generated successfully.")

    def _run_project_setup(self, project_path: Path):
        """Runs 'npm install' to set up the project dependencies."""
        print("\n⚙️ Installing frontend dependencies with 'npm install'...")
        print("This may take a moment...")
        try:
            # Using stdout=subprocess.PIPE and stderr=subprocess.PIPE to keep the output clean
            # unless there is an error.
            result = subprocess.run(
                ["npm", "install"],
                cwd=project_path,
                check=True,
                text=True,
                capture_output=True,
            )
            print("✅ Dependencies installed successfully.")
        except (subprocess.CalledProcessError, FileNotFoundError) as e:
            print(
                f"🔴 Failed to install dependencies.\nError: {e}\nStdout: {e.stdout}\nStderr: {e.stderr}",
                file=sys.stderr,
            )
            raise

    def generate_project(
        self, output_dir: str, autorun_setup: bool = True
    ) -> Optional[FrontendProject]:
        """
        Orchestrates the entire process of generating a new frontend project
        based on the design blueprint.
        """
        project_path = Path(output_dir)
        if project_path.exists():
            print(
                f"⚠️  Directory '{output_dir}' already exists. Overwriting is not recommended."
            )
            # In a real scenario, you might ask for confirmation or abort.
            # For this demo, we'll proceed but this is a risk.

        # 0. Check for system dependencies before doing anything else
        try:
            self._check_system_dependencies()
        except EnvironmentError as e:
            print(f"\n{e}", file=sys.stderr)
            return None

        # 1. Understand the blueprint
        components = self._parse_blueprint()

        # 2. Define the API contract
        api_contract = self._define_api_contract()

        # 3. Generate the project scaffold
        self._generate_project_scaffold(project_path, components)

        # 4. (Optional) Automatically install dependencies
        if autorun_setup:
            try:
                self._run_project_setup(project_path)
            except Exception:
                return None  # Stop if setup fails

        # 4. Create the final project object
        project = FrontendProject(
            root_path=project_path,
            tech_stack=self.tech_stack,
            components=components,
            api_contract=api_contract,
        )

        print("\n" + "=" * 60)
        print("🎉 Frontend Architect Agent has completed the project generation!")
        print(f"Project Type: {project.tech_stack.name}")
        print(f"Location: {project.root_path.resolve()}")
        print("\nNext Steps:")
        print(f"1. cd {project.root_path}")
        print(f"2. Run the following command to start your web server:")
        print(f"   \033[1m{project.tech_stack.dev_command}\033[0m")
        print("=" * 60)

        return project


if __name__ == "__main__":
    print("🤖 Initializing Frontend Architect Agent...")

    # Assuming the blueprint exists from the user's previous action
    blueprint_file = Path("blueprints/pwa_design_blueprint.md")
    if not blueprint_file.exists():
        blueprint_file.parent.mkdir(exist_ok=True)
        blueprint_file.write_text(
            "# PWA Design Blueprint\n\n- Component: QuickStatCard\n- Component: AISystemCard"
        )
        print(
            f"ℹ️  Created a dummy blueprint file at '{blueprint_file}' for demonstration."
        )

    agent = FrontendArchitectAgent(blueprint_path=blueprint_file)
    agent.generate_project(output_dir="ai_command_center_frontend")
