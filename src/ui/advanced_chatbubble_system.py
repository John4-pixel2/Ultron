"""
Advanced Chatbubble System mit Browser AI und Imagine Feature
Port-spezifische Chatbubbles mit Element Recognition und Drag & Drop
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

class ElementType(Enum):
    BUTTON = "button"
    INPUT = "input"
    CHART = "chart"
    METRIC = "metric"
    SIDEBAR = "sidebar"
    HEADER = "header"
    TEXT = "text"
    CONTAINER = "container"
    UNKNOWN = "unknown"

class ElementCategory(Enum):
    INTERACTION = "interaction"  # Buttons, Forms
    DATA = "data"              # Charts, Metrics
    NAVIGATION = "navigation"   # Menu, Sidebar
    CONTENT = "content"         # Text, Headers
    LAYOUT = "layout"          # Containers, Grids

@dataclass
class UIElement:
    """UI Element mit vollständiger Metadaten"""
    id: str
    element_type: ElementType
    category: ElementCategory
    selector: str
    text: str
    position: Tuple[int, int]  # x, y coordinates
    size: Tuple[int, int]      # width, height
    parent_id: Optional[str] = None
    children_ids: List[str] = None
    interactions: List[str] = None
    accessibility_label: Optional[str] = None
    state: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.children_ids is None:
            self.children_ids = []
        if self.interactions is None:
            self.interactions = []
        if self.state is None:
            self.state = {}

@dataclass
class PortContext:
    """Port-spezifischer Kontext"""
    port: int
    page_name: str
    url: str
    elements: List[UIElement]
    layout_structure: Dict[str, Any]
    user_patterns: List[str]
    common_issues: List[str]

class BrowserAIElementScanner:
    """KI-gestützte Element-Erkennung und Analyse"""
    
    def __init__(self):
        self.element_patterns = self._load_element_patterns()
        self.relationship_rules = self._load_relationship_rules()
        
    def _load_element_patterns(self) -> Dict[str, Dict]:
        """Lade Element-Muster für Kategorisierung"""
        return {
            "button": {
                "selectors": ["button", "[role='button']", ".stButton > button"],
                "indicators": ["click", "submit", "run", "start"],
                "category": ElementCategory.INTERACTION
            },
            "input": {
                "selectors": ["input", "textarea", "[role='textbox']"],
                "indicators": ["text", "email", "password"],
                "category": ElementCategory.INTERACTION
            },
            "chart": {
                "selectors": [".plotly", ".chart", "[data-testid*='chart']"],
                "indicators": ["graph", "plot", "visualization"],
                "category": ElementCategory.DATA
            },
            "metric": {
                "selectors": [".metric", "[data-testid*='metric']", ".stMetric"],
                "indicators": ["value", "rate", "count"],
                "category": ElementCategory.DATA
            }
        }
    
    def _load_relationship_rules(self) -> Dict[str, List[str]]:
        """Lade Regeln für Zusammenhangs-Erkennung"""
        return {
            "parent_child": [
                "div > button",
                "form > input",
                ".sidebar > .stButton"
            ],
            "siblings": [
                ".stColumns > div",
                ".st-row > div",
                "button + button"
            ],
            "related_data": [
                "metric + chart",
                "header + data",
                "input + button"
            ]
        }
    
    def scan_page_elements(self, port_context: PortContext) -> List[UIElement]:
        """Scanne und kategorisiere alle UI-Elemente"""
        elements = []
        
        # In Production: DOM parsing mit Selenium/Playwright
        # Jetzt: Mock-Daten für Demonstration
        mock_elements = self._generate_mock_elements(port_context)
        
        for element_data in mock_elements:
            element = self._create_ui_element(element_data)
            elements.append(element)
        
        # Beziehungen erkennen
        elements = self._establish_relationships(elements)
        
        return elements
    
    def _generate_mock_elements(self, port_context: PortContext) -> List[Dict]:
        """Generiere Mock-Elemente für Demonstration"""
        base_elements = [
            {
                "id": f"element_{port_context.port}_1",
                "type": "button",
                "text": "Run Orchestration",
                "position": (100, 200),
                "size": (150, 40)
            },
            {
                "id": f"element_{port_context.port}_2", 
                "type": "input",
                "text": "Enter your intent",
                "position": (100, 150),
                "size": (300, 30)
            },
            {
                "id": f"element_{port_context.port}_3",
                "type": "metric",
                "text": "System Health",
                "position": (50, 50),
                "size": (200, 80)
            },
            {
                "id": f"element_{port_context.port}_4",
                "type": "chart",
                "text": "Performance Metrics",
                "position": (400, 100),
                "size": (400, 300)
            }
        ]
        
        # Port-spezifische Elemente
        if port_context.port == 8501:
            base_elements.append({
                "id": f"element_{port_context.port}_5",
                "type": "sidebar",
                "text": "Navigation",
                "position": (0, 0),
                "size": (250, 600)
            })
        elif port_context.port == 8508:
            base_elements.append({
                "id": f"element_{port_context.port}_5",
                "type": "chart",
                "text": "Feedback Trends",
                "position": (100, 300),
                "size": (600, 400)
            })
        
        return base_elements
    
    def _create_ui_element(self, element_data: Dict) -> UIElement:
        """Erstelle UIElement aus Daten"""
        element_type_str = element_data["type"]
        element_type = ElementType(element_type_str) if element_type_str in [e.value for e in ElementType] else ElementType.UNKNOWN
        
        # Kategorie basierend auf Typ bestimmen
        category_map = {
            ElementType.BUTTON: ElementCategory.INTERACTION,
            ElementType.INPUT: ElementCategory.INTERACTION,
            ElementType.CHART: ElementCategory.DATA,
            ElementType.METRIC: ElementCategory.DATA,
            ElementType.SIDEBAR: ElementCategory.NAVIGATION,
            ElementType.HEADER: ElementCategory.CONTENT,
            ElementType.CONTAINER: ElementCategory.LAYOUT
        }
        
        category = category_map.get(element_type, ElementCategory.CONTENT)
        
        return UIElement(
            id=element_data["id"],
            element_type=element_type,
            category=category,
            selector=f"[data-testid='{element_data['id']}']",
            text=element_data["text"],
            position=element_data["position"],
            size=element_data["size"],
            accessibility_label=element_data["text"]
        )
    
    def _establish_relationships(self, elements: List[UIElement]) -> List[UIElement]:
        """Erkenne und etabliere Element-Beziehungen"""
        # Parent-Child Beziehungen
        for i, element in enumerate(elements):
            # Finde potenzielle Parents
            for other in elements:
                if other.id != element.id:
                    # Prüfe ob Element im Other enthalten ist
                    if self._is_child_of(element, other):
                        element.parent_id = other.id
                        other.children_ids.append(element.id)
        
        return elements
    
    def _is_child_of(self, child: UIElement, parent: UIElement) -> bool:
        """Prüfe ob Kind-Element im Parent enthalten ist"""
        child_x, child_y = child.position
        child_w, child_h = child.size
        parent_x, parent_y = parent.position
        parent_w, parent_h = parent.size
        
        return (parent_x <= child_x <= parent_x + parent_w and
                parent_y <= child_y <= parent_y + parent_h)

class ImagineFeature:
    """Drag & Drop 'Imagine' Feature für Dashboard-Erweiterung"""
    
    def __init__(self):
        self.feature_templates = self._load_feature_templates()
        self.integration_patterns = self._load_integration_patterns()
    
    def _load_feature_templates(self) -> Dict[str, Dict]:
        """Lade Feature-Templates für Drag & Drop"""
        return {
            "chart": {
                "name": "Interactive Chart",
                "description": "Add dynamic data visualization",
                "template": "chart_template.html",
                "dependencies": ["plotly", "pandas"],
                "integration_points": ["data_sources", "real_time_updates"]
            },
            "metric": {
                "name": "Live Metric",
                "description": "Real-time performance indicator",
                "template": "metric_template.html", 
                "dependencies": ["streamlit-metrics"],
                "integration_points": ["api_endpoints", "monitoring"]
            },
            "alert": {
                "name": "Smart Alert",
                "description": "Intelligent notification system",
                "template": "alert_template.html",
                "dependencies": ["websocket", "notification_service"],
                "integration_points": ["error_monitoring", "user_preferences"]
            },
            "agent": {
                "name": "AI Agent",
                "description": "Intelligent assistant component",
                "template": "agent_template.html",
                "dependencies": ["openai", "agent_framework"],
                "integration_points": ["knowledge_base", "orchestrator"]
            }
        }
    
    def _load_integration_patterns(self) -> Dict[str, List[str]]:
        """Lade Integrationsmuster"""
        return {
            "streamlit": [
                "st.markdown()",
                "st.plotly_chart()",
                "st.metric()",
                "st.container()"
            ],
            "react": [
                "<Component />",
                "useState()",
                "useEffect()",
                "import React"
            ],
            "vue": [
                "<template>",
                "data()",
                "methods:",
                "computed:"
            ]
        }
    
    def generate_feature_code(self, feature_type: str, target_port: int, position: Tuple[int, int]) -> Dict[str, Any]:
        """Generiere Code für neues Feature"""
        if feature_type not in self.feature_templates:
            raise ValueError(f"Unknown feature type: {feature_type}")
        
        template = self.feature_templates[feature_type]
        
        # Generiere port-spezifischen Code
        code_snippet = self._generate_code_snippet(template, target_port, position)
        
        return {
            "feature_type": feature_type,
            "target_port": target_port,
            "position": position,
            "code": code_snippet,
            "dependencies": template["dependencies"],
            "integration_points": template["integration_points"],
            "estimated_complexity": self._estimate_complexity(feature_type),
            "generated_at": datetime.now().isoformat()
        }
    
    def _generate_code_snippet(self, template: Dict, port: int, position: Tuple[int, int]) -> str:
        """Generiere spezifischen Code-Snippet"""
        x, y = position
        
        if template["name"] == "Interactive Chart":
            return f"""
# Interactive Chart - Generated at position ({x}, {y})
import plotly.express as px
import pandas as pd

# Chart container
col1, col2 = st.columns([2, 1])
with col1:
    st.subheader("Dynamic Chart Visualization")
    
    # Sample data - replace with real data source
    chart_data = pd.DataFrame({{
        'x': range(10),
        'y': [i**2 for i in range(10)]
    }})
    
    fig = px.line(chart_data, x='x', y='y', title='Real-time Data')
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("Chart Controls")
    # Add interactive controls here
    refresh_rate = st.slider("Refresh Rate (seconds)", 1, 60, 5)
    
# Integration point: Connect to real data sources
# TODO: Replace mock data with actual API calls
"""
        
        elif template["name"] == "Live Metric":
            return f"""
# Live Metric - Generated at position ({x}, {y})
import time

# Metric container
metric_col1, metric_col2, metric_col3 = st.columns(3)

with metric_col1:
    st.metric(
        label="System Performance",
        value="98.5%",
        delta="+2.3%"
    )

with metric_col2:
    st.metric(
        label="Active Users", 
        value="1,234",
        delta="+156"
    )

with metric_col3:
    st.metric(
        label="Response Time",
        value="1.2s",
        delta="-0.3s"
    )

# Auto-refresh logic
if st.button("Refresh Metrics"):
    st.rerun()
    
# Integration point: Connect to monitoring API
# TODO: Replace with real metrics from monitoring system
"""
        
        return f"""
# {template['name']} - Generated at position ({x}, {y})
# Feature implementation for port {port}
# Dependencies: {', '.join(template['dependencies'])}

st.subheader("{template['description']}")
st.info("This is a generated feature. Customize as needed.")

# TODO: Implement full feature logic
# Integration points: {', '.join(template['integration_points'])}
"""
    
    def _estimate_complexity(self, feature_type: str) -> str:
        """Schätze Implementierungskomplexität"""
        complexity_map = {
            "chart": "medium",
            "metric": "low", 
            "alert": "high",
            "agent": "very_high"
        }
        return complexity_map.get(feature_type, "medium")

class AdvancedChatbubble:
    """Erweiterte Chatbubble mit Port-spezifischen Funktionen"""
    
    def __init__(self, port: int):
        self.port = port
        self.scanner = BrowserAIElementScanner()
        self.imagine = ImagineFeature()
        self.port_context = self._create_port_context(port)
        self.elements = []
        self.chat_history = []
        
    def _create_port_context(self, port: int) -> PortContext:
        """Erstelle port-spezifischen Kontext"""
        port_names = {
            8501: "ai_production_dashboard",
            8502: "modern_master_sommelier", 
            8503: "hall_of_agents",
            8504: "analytics",
            8505: "agentic_lab",
            8508: "feedback_dashboard"
        }
        
        return PortContext(
            port=port,
            page_name=port_names.get(port, f"port_{port}"),
            url=f"http://localhost:{port}",
            elements=[],
            layout_structure={},
            user_patterns=[],
            common_issues=[]
        )
    
    def scan_and_analyze(self) -> Dict[str, Any]:
        """Scanne Seite und analysiere Elemente"""
        self.elements = self.scanner.scan_page_elements(self.port_context)
        self.port_context.elements = self.elements
        
        # Generiere Insights
        insights = self._generate_insights()
        
        return {
            "port": self.port,
            "elements_found": len(self.elements),
            "categories": self._get_category_summary(),
            "insights": insights,
            "suggestions": self._generate_suggestions()
        }
    
    def _generate_insights(self) -> List[str]:
        """Generiere KI-basierte Insights"""
        insights = []
        
        # Element-Analyse
        button_count = len([e for e in self.elements if e.element_type == ElementType.BUTTON])
        chart_count = len([e for e in self.elements if e.element_type == ElementType.CHART])
        
        if button_count > 5:
            insights.append(f"High button density ({button_count}) - consider grouping")
        
        if chart_count == 0:
            insights.append("No data visualizations found - consider adding charts")
        
        # Layout-Analyse
        if len(self.elements) < 10:
            insights.append("Sparse layout - opportunity for more features")
        elif len(self.elements) > 30:
            insights.append("Dense layout - consider simplification")
        
        # Port-spezifische Insights
        if self.port == 8501:
            insights.append("Production dashboard - add real-time monitoring")
        elif self.port == 8508:
            insights.append("Feedback dashboard - enhance with trend analysis")
        
        return insights
    
    def _get_category_summary(self) -> Dict[str, int]:
        """Zusammenfassung nach Kategorien"""
        summary = {}
        for element in self.elements:
            category = element.category.value
            summary[category] = summary.get(category, 0) + 1
        return summary
    
    def _generate_suggestions(self) -> List[Dict[str, str]]:
        """Generiere proaktive Vorschläge"""
        suggestions = []
        
        # Basierend auf fehlenden Elementen
        categories = self._get_category_summary()
        
        if categories.get("data", 0) < 2:
            suggestions.append({
                "type": "add_feature",
                "suggestion": "Add data visualization",
                "feature": "chart",
                "reason": "Improve data insights"
            })
        
        if categories.get("interaction", 0) < 3:
            suggestions.append({
                "type": "add_feature", 
                "suggestion": "Add interactive controls",
                "feature": "metric",
                "reason": "Enhance user engagement"
            })
        
        # Basierend auf Port
        if self.port == 8502:
            suggestions.append({
                "type": "enhance",
                "suggestion": "Add AI agent integration",
                "feature": "agent",
                "reason": "Master Sommelier should have AI assistant"
            })
        
        return suggestions
    
    def imagine_feature(self, feature_type: str, position: Tuple[int, int]) -> Dict[str, Any]:
        """Generiere neues Feature via Imagine"""
        return self.imagine.generate_feature_code(feature_type, self.port, position)
    
    def get_element_by_id(self, element_id: str) -> Optional[UIElement]:
        """Finde Element per ID"""
        for element in self.elements:
            if element.id == element_id:
                return element
        return None
    
    def get_elements_by_category(self, category: ElementCategory) -> List[UIElement]:
        """Finde Elemente per Kategorie"""
        return [e for e in self.elements if e.category == category]
    
    def render_advanced_chatbubble_html(self) -> str:
        """Rendere erweiterte Chatbubble HTML"""
        return f"""
        <div id="advanced-chatbubble-{self.port}" class="advanced-chatbubble">
            <div class="chatbubble-toggle" data-port="{self.port}">
                <span>AI</span>
            </div>
            <div class="chatbubble-content" id="chatbubble-content-{self.port}">
                <div class="chatbubble-header">
                    <h4>AI Assistant - Port {self.port}</h4>
                    <button class="close-btn" data-port="{self.port}">×</button>
                </div>
                <div class="chatbubble-body">
                    <div class="tabs">
                        <button class="tab-btn active" data-port="{self.port}" data-tab="elements">Elements</button>
                        <button class="tab-btn" data-port="{self.port}" data-tab="imagine">Imagine</button>
                        <button class="tab-btn" data-port="{self.port}" data-tab="insights">Insights</button>
                    </div>
                    
                    <div id="tab-elements-{self.port}" class="tab-content active">
                        <div class="element-list" id="element-list-{self.port}">
                            <!-- Elements will be populated by JavaScript -->
                        </div>
                    </div>
                    
                    <div id="tab-imagine-{self.port}" class="tab-content">
                        <div class="imagine-panel">
                            <h5>Drag & Drop New Features</h5>
                            <div class="feature-templates">
                                <div class="feature-card" draggable="true" data-feature="chart">
                                    <div class="feature-icon">??</div>
                                    <div class="feature-name">Chart</div>
                                </div>
                                <div class="feature-card" draggable="true" data-feature="metric">
                                    <div class="feature-icon">??</div>
                                    <div class="feature-name">Metric</div>
                                </div>
                                <div class="feature-card" draggable="true" data-feature="alert">
                                    <div class="feature-icon">??</div>
                                    <div class="feature-name">Alert</div>
                                </div>
                                <div class="feature-card" draggable="true" data-feature="agent">
                                    <div class="feature-icon">??</div>
                                    <div class="feature-name">AI Agent</div>
                                </div>
                            </div>
                            <div class="drop-zone" id="drop-zone-{self.port}">
                                Drop features here to add them
                            </div>
                        </div>
                    </div>
                    
                    <div id="tab-insights-{self.port}" class="tab-content">
                        <div class="insights-panel" id="insights-{self.port}">
                            <!-- Insights will be populated by JavaScript -->
                        </div>
                    </div>
                </div>
            </div>
        </div>
        
        <style>
        .advanced-chatbubble {{
            position: fixed !important;
            bottom: 20px !important;
            right: 20px !important;
            z-index: 99999 !important;
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }}
        
        .chatbubble-toggle {{
            width: 50px;
            height: 50px;
            border-radius: 50%;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            display: flex;
            align-items: center;
            justify-content: center;
            cursor: pointer;
            box-shadow: 0 4px 20px rgba(0,0,0,0.3);
            transition: all 0.3s ease;
            font-size: 12px;
            font-weight: bold;
        }}
        
        .chatbubble-content {{
            position: absolute;
            bottom: 70px;
            right: 0;
            width: 400px;
            max-height: 500px;
            background: white;
            border-radius: 12px;
            box-shadow: 0 10px 40px rgba(0,0,0,0.2);
            display: none;
            overflow: hidden;
        }}
        
        .chatbubble-content.active {{
            display: block;
            animation: slideUp 0.3s ease;
        }}
        
        .tabs {{
            display: flex;
            border-bottom: 1px solid #e0e0e0;
        }}
        
        .tab-btn {{
            flex: 1;
            padding: 10px;
            border: none;
            background: #f8f9fa;
            cursor: pointer;
            transition: all 0.2s ease;
        }}
        
        .tab-btn.active {{
            background: #667eea;
            color: white;
        }}
        
        .tab-content {{
            display: none;
            padding: 15px;
            max-height: 350px;
            overflow-y: auto;
        }}
        
        .tab-content.active {{
            display: block;
        }}
        
        .feature-templates {{
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: 10px;
            margin-bottom: 15px;
        }}
        
        .feature-card {{
            padding: 15px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            text-align: center;
            cursor: move;
            transition: all 0.2s ease;
        }}
        
        .feature-card:hover {{
            border-color: #667eea;
            transform: translateY(-2px);
        }}
        
        .drop-zone {{
            border: 2px dashed #ccc;
            border-radius: 8px;
            padding: 30px;
            text-align: center;
            color: #666;
        }}
        
        .drop-zone.active {{
            border-color: #667eea;
            background: #f0f4ff;
        }}
        
        .element-item {{
            padding: 8px;
            border: 1px solid #e0e0e0;
            border-radius: 4px;
            margin-bottom: 5px;
            font-size: 12px;
        }}
        
        .element-type {{
            display: inline-block;
            padding: 2px 6px;
            border-radius: 3px;
            background: #667eea;
            color: white;
            font-size: 10px;
            margin-right: 5px;
        }}
        </style>
        
        <script src="/static/js/advanced_chatbubble.js"></script>
        
        function showTab(port, tabName) {{
            // Hide all tabs
            document.querySelectorAll(`[id^="tab-"][id*="-${{port}}"]`).forEach(tab => {{
                tab.classList.remove('active');
            }});
            
            // Remove active from all buttons
            document.querySelectorAll(`[id="tab-elements-${{port}}"]`).forEach(btn => {{
                btn.classList.remove('active');
            }});
            
            // Show selected tab
            document.getElementById(`tab-${{tabName}}-${{port}}`).classList.add('active');
            
            // Load content based on tab
            if (tabName === 'elements') {{
                loadElements(port);
            }} else if (tabName === 'insights') {{
                loadInsights(port);
            }}
        }}
        
        function loadElements(port) {{
            fetch(`/api/chatbubble/${{port}}/elements`)
                .then(response => response.json())
                .then(data => {{
                    const elementList = document.getElementById(`element-list-${{port}}`);
                    elementList.innerHTML = '';
                    
                    data.elements.forEach(element => {{
                        const item = document.createElement('div');
                        item.className = 'element-item';
                        item.innerHTML = `
                            <span class="element-type">${{element.category}}</span>
                            ${{element.text}} (${{element.position}})
                        `;
                        elementList.appendChild(item);
                    }});
                }})
                .catch(error => console.error('Error loading elements:', error));
        }}
        
        function loadInsights(port) {{
            fetch(`/api/chatbubble/${{port}}/insights`)
                .then(response => response.json())
                .then(data => {{
                    const insightsPanel = document.getElementById(`insights-${{port}}`);
                    insightsPanel.innerHTML = '';
                    
                    data.insights.forEach(insight => {{
                        const item = document.createElement('div');
                        item.className = 'element-item';
                        item.innerHTML = `?? ${{insight}}`;
                        insightsPanel.appendChild(item);
                    }});
                }})
                .catch(error => console.error('Error loading insights:', error));
        }}
        
        // Initialize chatbubble when DOM is ready
        document.addEventListener('DOMContentLoaded', function() {{
            console.log('DOM loaded, initializing chatbubble...');
            
            // Add click listeners to all chatbubble toggles
            const toggles = document.querySelectorAll('.chatbubble-toggle');
            console.log('Found toggles:', toggles.length);
            
            toggles.forEach(toggle => {{
                toggle.addEventListener('click', function(e) {{
                    e.preventDefault();
                    e.stopPropagation();
                    
                    // Extract port from closest chatbubble
                    const chatbubble = this.closest('.advanced-chatbubble');
                    if (chatbubble) {{
                        const port = chatbubble.id.split('-')[2];
                        console.log('Click detected on port:', port);
                        toggleAdvancedChatbubble(port);
                    }}
                }});
            }});
            
            // Drag and Drop functionality
            const featureCards = document.querySelectorAll('.feature-card');
            const dropZones = document.querySelectorAll('.drop-zone');
            
            featureCards.forEach(card => {{
                card.addEventListener('dragstart', (e) => {{
                    e.dataTransfer.setData('feature', card.dataset.feature);
                    e.dataTransfer.setData('port', card.closest('.advanced-chatbubble').id.split('-')[2]);
                }});
            }});
            
            dropZones.forEach(zone => {{
                zone.addEventListener('dragover', (e) => {{
                    e.preventDefault();
                    zone.classList.add('active');
                }});
                
                zone.addEventListener('dragleave', () => {{
                    zone.classList.remove('active');
                }});
                
                zone.addEventListener('drop', (e) => {{
                    e.preventDefault();
                    zone.classList.remove('active');
                    
                    const feature = e.dataTransfer.getData('feature');
                    const port = e.dataTransfer.getData('port');
                    
                    // Call imagine API
                    fetch(`/api/chatbubble/${{port}}/imagine`, {{
                        method: 'POST',
                        headers: {{
                            'Content-Type': 'application/json'
                        }},
                        body: JSON.stringify({{
                            feature: feature,
                            position: [100, 100] // Default position
                        }})
                    }})
                    .then(response => response.json())
                    .then(data => {{
                        alert(`Feature generated: ${{data.code.substring(0, 100)}}...`);
                        console.log('Generated feature:', data);
                    }});
                }});
            }});
        }});
        </script>
        """

# Port-spezifische Chatbubble Manager
class PortChatbubbleManager:
    """Verwaltung aller port-spezifischen Chatbubbles"""
    
    def __init__(self):
        self.chatbubbles = {}
        self.active_ports = [8501, 8502, 8503, 8504, 8505, 8508]
        
    def initialize_all_ports(self):
        """Initialisiere alle Chatbubbles"""
        for port in self.active_ports:
            self.chatbubbles[port] = AdvancedChatbubble(port)
    
    def get_chatbubble(self, port: int) -> AdvancedChatbubble:
        """Hole Chatbubble für spezifischen Port"""
        if port not in self.chatbubbles:
            self.chatbubbles[port] = AdvancedChatbubble(port)
        return self.chatbubbles[port]
    
    def scan_all_ports(self) -> Dict[int, Dict[str, Any]]:
        """Scanne alle Ports"""
        results = {}
        for port in self.active_ports:
            try:
                chatbubble = self.get_chatbubble(port)
                results[port] = chatbubble.scan_and_analyze()
            except Exception as e:
                results[port] = {"error": str(e)}
        return results

# Global instance
port_chatbubble_manager = PortChatbubbleManager()
