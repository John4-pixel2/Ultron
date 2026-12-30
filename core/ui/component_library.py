"""
🎨 UX/UI Component Library - Extraordinary Experiences

Provides pre-built UI components for rapid interface development.
"""

import json
import logging
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


@dataclass
class ComponentTemplate:
    """Template for UI component generation."""
    name: str
    component_type: str
    description: str
    props: Dict[str, str] = field(default_factory=dict)
    state: Dict[str, Any] = field(default_factory=dict)
    style: Dict[str, Any] = field(default_factory=dict)
    children: List['ComponentTemplate'] = field(default_factory=list)
    framework: str = "streamlit"
    
    def __post_init__(self):
        valid_types = ["widget", "layout", "chart", "form", "navigation", "card", "modal", "table"]
        if self.component_type not in valid_types:
            raise ValueError(f"Invalid component_type: {self.component_type}")
        valid_frameworks = ["streamlit", "react", "svelte", "html", "vue"]
        if self.framework not in valid_frameworks:
            raise ValueError(f"Invalid framework: {self.framework}")


class UIComponentLibrary:
    """Library of UI components for extraordinary experiences."""
    
    def __init__(self, framework: str = "streamlit", theme: str = "modern"):
        self.framework = framework
        self.theme = theme
        self.components: Dict[str, ComponentTemplate] = {}
        self._load_default_components()
    
    def _load_default_components(self):
        """Load default component templates"""
        defaults = [
            ComponentTemplate(name="DashboardLayout", component_type="layout",
                description="Full dashboard layout with sidebar and main content",
                props={"sidebar_width": "int", "title": "str", "logo": "str"},
                framework=self.framework),
            ComponentTemplate(name="CardGrid", component_type="layout",
                description="Responsive grid of cards",
                props={"columns": "int", "gap": "str", "cards": "list"},
                framework=self.framework),
            ComponentTemplate(name="MetricCard", component_type="widget",
                description="Display a key metric with value and change indicator",
                props={"title": "str", "value": "str", "change": "float", "icon": "str"},
                framework=self.framework),
            ComponentTemplate(name="ProgressTracker", component_type="widget",
                description="Visual progress tracker with steps",
                props={"steps": "list", "current_step": "int", "show_labels": "bool"},
                framework=self.framework),
        ]
        for component in defaults:
            self.register(component)
    
    def register(self, component: ComponentTemplate):
        """Register a component in the library"""
        self.components[component.name] = component
        logger.info(f"Registered component: {component.name}")
    
    def get(self, name: str) -> Optional[ComponentTemplate]:
        return self.components.get(name)
    
    def generate_component(self, template: ComponentTemplate, output_dir: str = "./components") -> Dict[str, Any]:
        """Generate component code from template."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        generators = {
            "streamlit": self._generate_streamlit_component,
            "react": self._generate_react_component,
        }
        generator = generators.get(self.framework, self._generate_streamlit_component)
        files = generator(template, output_path)
        
        return {"component": template.name, "framework": self.framework, "path": str(output_path), "files": files}
    
    def _generate_streamlit_component(self, template: ComponentTemplate, output_path: Path) -> List[str]:
        """Generate Streamlit component"""
        files = []
        component_file = output_path / f"{template.name.lower()}.py"
        
        code_lines = [
            '"""',
            f'{template.name} - {template.description}',
            'Generated for Streamlit',
            '"""',
            '',
            'import streamlit as st',
            'from typing import Any, Dict, List, Optional',
            ''
        ]
        
        if template.component_type == "chart":
            code_lines.extend(['import plotly.express as px', 'import pandas as pd', ''])
        
        code_lines.extend([
            f'def render_{template.name.lower()}(',
            '    *,'
        ])
        
        for prop_name, prop_type in template.props.items():
            default_value = self._get_default_value(prop_type)
            code_lines.append(f'    {prop_name}: {prop_type} = {default_value},')
        
        code_lines.extend([
            '):',
            f'    """Render {template.name} component"""',
            ''
        ])
        
        if template.component_type == "widget":
            code_lines.extend(self._generate_widget_body(template))
        elif template.component_type == "layout":
            code_lines.extend(self._generate_layout_body(template))
        
        code_lines.extend(['', '', '# Usage example', 'if __name__ == "__main__":'])
        code_lines.extend([f'    st.title("{template.name}")', f'    render_{template.name.lower()}()', ''])
        
        with open(component_file, 'w') as f:
            f.write('\n'.join(code_lines))
        
        files.append(str(component_file))
        return files
    
    def _generate_layout_body(self, template: ComponentTemplate) -> List[str]:
        if template.name == "DashboardLayout":
            return [
                '    with st.sidebar:',
                '        if logo:',
                '            st.image(logo, width=200)',
                '        st.title(title)',
                '        st.markdown("---")',
                '',
                '    st.markdown("Main content area")',
            ]
        elif template.name == "CardGrid":
            return [
                '    cols = st.columns(columns)',
                '    for i, card in enumerate(cards):',
                '        with cols[i % columns]:',
                '            st.subheader(card.get("title", ""))',
                '            st.write(card.get("content", ""))',
            ]
        return ['    st.write("Layout component")']
    
    def _generate_widget_body(self, template: ComponentTemplate) -> List[str]:
        if template.name == "MetricCard":
            return [
                '    col1, col2 = st.columns([3, 1])',
                '    with col1:',
                '        st.metric(label=title, value=value, delta=f"{change:+.1%}" if change else None)',
                '    with col2:',
                '        if icon:',
                '            st.markdown(f"<h1 style=text-align: center>{icon}</h1>", unsafe_allow_html=True)',
            ]
        elif template.name == "ProgressTracker":
            return [
                '    progress = (current_step + 1) / len(steps)',
                '    st.progress(progress)',
                '    if show_labels:',
                '        cols = st.columns(len(steps))',
                '        for i, (col, step) in enumerate(zip(cols, steps)):',
                '            with col:',
                '                status = "✓" if i < current_step else ("→" if i == current_step else "○")',
                '                st.write(f"{status} {step}")',
            ]
        return ['    st.write(f"Widget: {title}")']
    
    def _generate_react_component(self, template: ComponentTemplate, output_path: Path) -> List[str]:
        """Generate React component - simplified version"""
        files = []
        component_file = output_path / f"{template.name}.jsx"
        
        lines = [
            "import React from 'react';",
            "import PropTypes from 'prop-types';",
            "",
            f"// {template.name} - {template.description}",
            f"const {template.name} = (props) => {{",
            "  return (",
            f'    <div className="{template.name.lower()}">',
            f"      <h3>{template.name}</h3>",
            "    </div>",
            "  );",
            "};",
            "",
            f"export default {template.name};",
            ""
        ]
        
        with open(component_file, 'w') as f:
            f.write('\n'.join(lines))
        
        files.append(str(component_file))
        return files
    
    def _get_default_value(self, prop_type: str, for_js: bool = False) -> str:
        defaults = {
            "str": '""' if not for_js else "''",
            "string": '""' if not for_js else "''",
            "int": "0", "integer": "0", "float": "0.0", "number": "0",
            "bool": "False" if not for_js else "false",
            "boolean": "False" if not for_js else "false",
            "list": "[]", "array": "[]",
            "dict": "{}", "object": "{}",
            "callable": "None" if not for_js else "null",
            "DataFrame": "None" if not for_js else "null",
        }
        return defaults.get(prop_type, "None" if not for_js else "null")
    
    def create_dashboard(self, title: str, components: List[ComponentTemplate], output_dir: str = "./dashboard") -> Dict[str, Any]:
        """Create a complete dashboard with multiple components."""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        dashboard_file = output_path / "dashboard.py"
        
        imports = [f'"""{title} - Dashboard"""', '', 'import streamlit as st', 'from pathlib import Path', '']
        for comp in components:
            imports.append(f'from {comp.name.lower()} import render_{comp.name.lower()}')
        
        imports.extend(['', 'st.set_page_config(page_title="' + title + '", layout="wide")', '', f'st.title("{title}")', 'st.markdown("---")', ''])
        
        body = []
        for comp in components:
            body.extend([f'# {comp.name}', f'render_{comp.name.lower()}()', 'st.markdown("---")', ''])
        
        with open(dashboard_file, 'w') as f:
            f.write('\n'.join(imports + body))
        
        files = [str(dashboard_file)]
        for comp in components:
            result = self.generate_component(comp, output_dir)
            files.extend(result['files'])
        
        return {"dashboard": title, "framework": self.framework, "path": str(output_path), "files": files, "components": [c.name for c in components]}
    
    def export_component(self, template: ComponentTemplate, output_path: str):
        """Export a component template for sharing"""
        export_data = {
            "name": template.name,
            "component_type": template.component_type,
            "description": template.description,
            "props": template.props,
            "state": template.state,
            "style": template.style,
            "framework": template.framework,
            "children": [{"name": child.name, "component_type": child.component_type} for child in template.children]
        }
        with open(output_path, 'w') as f:
            json.dump(export_data, f, indent=2)
    
    def import_component(self, template_path: str) -> ComponentTemplate:
        """Import a component template"""
        with open(template_path, 'r') as f:
            data = json.load(f)
        template = ComponentTemplate(
            name=data["name"],
            component_type=data["component_type"],
            description=data["description"],
            props=data.get("props", {}),
            state=data.get("state", {}),
            style=data.get("style", {}),
            framework=data.get("framework", "streamlit")
        )
        self.register(template)
        return template


def quick_component(name: str, component_type: str = "widget", framework: str = "streamlit", output_dir: str = "./components") -> Dict[str, Any]:
    """Quickly generate a component."""
    library = UIComponentLibrary(framework=framework)
    template = ComponentTemplate(
        name=name,
        component_type=component_type,
        description=f"A {component_type} component",
        props={"title": "str", "data": "Any"},
        framework=framework
    )
    return library.generate_component(template, output_dir)


def quick_dashboard(title: str, component_names: List[str], framework: str = "streamlit", output_dir: str = "./dashboard") -> Dict[str, Any]:
    """Quickly create a dashboard with pre-defined components."""
    library = UIComponentLibrary(framework=framework)
    components = [library.get(name) for name in component_names if library.get(name)]
    return library.create_dashboard(title, components, output_dir)
