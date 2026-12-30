"""
🔨 Developer Experience (DX) Layer - ToolTemplate & QuickScaffold
"""

import json
import logging
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class ToolTemplate:
    """Template for creating new tools"""
    name: str
    tool_type: str
    description: str
    capabilities: List[str] = field(default_factory=list)
    entry_point: str = "main.py"
    dependencies: List[str] = field(default_factory=list)
    config: Dict[str, Any] = field(default_factory=dict)
    files: Dict[str, str] = field(default_factory=dict)
    
    def __post_init__(self):
        if not self.name:
            raise ValueError("Tool name is required")
        if self.tool_type not in ["cli", "web", "api", "agent"]:
            raise ValueError(f"Invalid tool_type: {self.tool_type}")
        if not self.files:
            self.files = self._generate_default_files()
    
    def _generate_default_files(self) -> Dict[str, str]:
        generators = {
            "cli": self._generate_cli_files,
            "web": self._generate_web_files,
            "api": self._generate_api_files,
            "agent": self._generate_agent_files
        }
        generator = generators.get(self.tool_type, self._generate_cli_files)
        return generator()
    
    def _generate_cli_files(self) -> Dict[str, str]:
        lines = [
            "#!/usr/bin/env python3",
            f"# {self.name} - {self.description}",
            "",
            "import argparse",
            "import logging",
            "",
            "logging.basicConfig(level=logging.INFO)",
            "logger = logging.getLogger(__name__)",
            "",
            "",
            "def main():",
            f'    parser = argparse.ArgumentParser(description="{self.description}")',
            '    parser.add_argument("--input", "-i", help="Input file")',
            '    parser.add_argument("--output", "-o", help="Output file")',
            "    args = parser.parse_args()",
            "    ",
            f'    logger.info("Running {self.name}")',
            "    ",
            "    if args.input:",
            "        result = process_input(args.input)",
            "        if args.output:",
            "            save_output(result, args.output)",
            "        else:",
            '            print(result)',
            "",
            "",
            'def process_input(input_data: str) -> dict:',
            '    return {"status": "success", "data": input_data}',
            "",
            "",
            "def save_output(data: dict, output_path: str):",
            "    import json",
            "    with open(output_path, 'w') as f:",
            "        json.dump(data, f, indent=2)",
            '    logger.info(f"Output saved to {output_path}")',
            "",
            "",
            'if __name__ == "__main__":',
            "    main()",
            ""
        ]
        main_content = "\n".join(lines)
        
        config_content = json.dumps({
            "name": self.name,
            "type": "cli",
            "description": self.description,
            "capabilities": self.capabilities
        }, indent=2)
        
        return {
            self.entry_point: main_content,
            "config.json": config_content,
            "requirements.txt": "# Add dependencies\n"
        }
    
    def _generate_web_files(self) -> Dict[str, str]:
        lines = [
            "import streamlit as st",
            "",
            f'st.set_page_config(page_title="{self.name}", layout="wide")',
            f'st.title("{self.name}")',
            f'st.markdown("{self.description}")',
            "",
            'st.write("Tool content here")',
            ""
        ]
        app_content = "\n".join(lines)
        return {
            "app.py": app_content,
            "config.json": json.dumps({"name": self.name, "type": "web"})
        }
    
    def _generate_api_files(self) -> Dict[str, str]:
        lines = [
            "from fastapi import FastAPI",
            "",
            f'app = FastAPI(title="{self.name}", description="{self.description}")',
            "",
            '@app.get("/health")',
            "async def health_check():",
            '    return {"status": "healthy"}',
            "",
            "",
            'if __name__ == "__main__":',
            "    import uvicorn",
            '    uvicorn.run(app, host="0.0.0.0", port=8000)',
            ""
        ]
        api_content = "\n".join(lines)
        return {
            "main.py": api_content,
            "config.json": json.dumps({"name": self.name, "type": "api"}),
            "requirements.txt": "fastapi\nuvicorn\n"
        }
    
    def _generate_agent_files(self) -> Dict[str, str]:
        agent_name = self.name.replace(" ", "")
        agent_id = self.name.lower().replace(" ", "_") + "_agent"
        lines = [
            f'"""{self.name} - AI Agent"""',
            "",
            "from core.orchestrator.swarm_orchestrator import BaseAgent",
            "",
            f"class {agent_name}Agent(BaseAgent):",
            "    def __init__(self):",
            f'        super().__init__("{agent_id}")',
            f"        self.capabilities = {self.capabilities}",
            ""
        ]
        agent_content = "\n".join(lines)
        return {
            "agent.py": agent_content,
            "config.json": json.dumps({"name": self.name, "type": "agent"})
        }


class QuickScaffold:
    """Rapid scaffolding system for creating new tools"""
    
    def __init__(self, output_dir: str = "./tools"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.scaffold_history: List[Dict] = []
    
    def create_from_template(self, template: ToolTemplate) -> Dict[str, Any]:
        tool_name = template.name.lower().replace(" ", "_")
        tool_dir = self.output_dir / tool_name
        tool_dir.mkdir(parents=True, exist_ok=True)
        
        files_created = []
        for filename, content in template.files.items():
            file_path = tool_dir / filename
            with open(file_path, 'w') as f:
                f.write(content)
            files_created.append(filename)
        
        result = {
            "tool_name": template.name,
            "tool_type": template.tool_type,
            "path": str(tool_dir),
            "files_created": files_created,
            "timestamp": datetime.now().isoformat()
        }
        self.scaffold_history.append(result)
        return result


class TemplateRegistry:
    """Registry for managing tool templates"""
    
    def __init__(self, registry_path: str = None):
        if registry_path is None:
            registry_path = Path.home() / ".agentic_toolkit" / "templates"
        self.registry_path = Path(registry_path)
        self.registry_path.mkdir(parents=True, exist_ok=True)
        self.templates: Dict[str, ToolTemplate] = {}
        self._load_default_templates()
    
    def _load_default_templates(self):
        defaults = [
            ToolTemplate("DataProcessor", "cli", "Process data files"),
            ToolTemplate("Dashboard", "web", "Interactive dashboard"),
            ToolTemplate("APIEndpoint", "api", "REST API endpoint"),
            ToolTemplate("AnalysisAgent", "agent", "AI analysis agent")
        ]
        for template in defaults:
            self.register(template)
    
    def register(self, template: ToolTemplate):
        self.templates[template.name] = template
    
    def get(self, name: str) -> Optional[ToolTemplate]:
        return self.templates.get(name)


def quick_tool(name: str, tool_type: str = "cli", description: str = None, output_dir: str = "./tools") -> Dict[str, Any]:
    if description is None:
        description = f"A {tool_type} tool"
    template = ToolTemplate(name=name, tool_type=tool_type, description=description)
    scaffold = QuickScaffold(output_dir=output_dir)
    return scaffold.create_from_template(template)
