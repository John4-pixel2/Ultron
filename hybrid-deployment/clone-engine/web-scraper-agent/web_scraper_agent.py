"""
WebScraperAgent - Echter Browser-basierter Scraper mit Playwright
===============================================================
Dieser Agent kann echte Webseiten analysieren, DOM extrahieren,
CSS analysieren, APIs intercepten und React-Code generieren.
"""

import asyncio
import json
import re
from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, List, Optional, Set
from urllib.parse import urljoin, urlparse
import uuid


@dataclass
class ExtractedComponent:
    """Repräsentiert eine extrahierte UI-Komponente aus dem DOM"""
    component_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    tag: str = "div"
    class_name: str = ""
    id: str = ""
    text_content: str = ""
    computed_styles: Dict[str, str] = field(default_factory=dict)
    attributes: Dict[str, str] = field(default_factory=dict)
    children: List['ExtractedComponent'] = field(default_factory=list)
    bounding_box: Dict[str, float] = field(default_factory=lambda: {"x": 0, "y": 0, "width": 0, "height": 0})
    is_interactive: bool = False
    screenshot_path: Optional[str] = None


@dataclass
class APIEndpoint:
    """Repräsentiert einen intercepted API Endpoint"""
    endpoint_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    method: str = "GET"
    url: str = ""
    path: str = ""
    headers: Dict[str, str] = field(default_factory=dict)
    request_body: Optional[Dict] = None
    response_body: Optional[Dict] = None
    status_code: int = 0
    timestamp: datetime = field(default_factory=datetime.now)
    is_auth_required: bool = False


@dataclass
class DesignSystem:
    """Extrahiertes Design-System (Farben, Typography, Spacing)"""
    colors: Dict[str, str] = field(default_factory=dict)
    typography: Dict[str, Any] = field(default_factory=dict)
    spacing: Dict[str, str] = field(default_factory=dict)
    border_radius: Dict[str, str] = field(default_factory=dict)
    shadows: Dict[str, str] = field(default_factory=dict)
    breakpoints: Dict[str, int] = field(default_factory=lambda: {"mobile": 640, "tablet": 1024, "desktop": 1280})


class WebScraperAgent:
    """
    Echter Web-Scraper-Agent mit Playwright.
    Analysiert Live-Webseiten und extrahiert alle relevanten Daten.
    """
    
    def __init__(self):
        self.browser = None
        self.context = None
        self.page = None
        self.intercepted_requests: List[APIEndpoint] = []
        self.extracted_components: List[ExtractedComponent] = []
        self.design_system = DesignSystem()
        self.base_url = ""
        print("🕷️  WebScraperAgent initialisiert")
        print("   (Playwright wird bei Bedarf geladen)")
    
    async def _init_browser(self, headless: bool = True):
        """Initialisiere Playwright Browser"""
        try:
            from playwright.async_api import async_playwright
        except ImportError:
            print("❌ Playwright nicht installiert!")
            print("   Installiere mit: pip install playwright")
            print("   Dann: playwright install chromium")
            raise
        
        self.playwright = await async_playwright().start()
        self.browser = await self.playwright.chromium.launch(headless=headless)
        self.context = await self.browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
        )
        self.page = await self.context.new_page()
        
        # Setup request interception
        await self._setup_request_interception()
        
        print("✅ Browser initialisiert (Chromium)")
    
    async def _setup_request_interception(self):
        """Richte API-Request-Interception ein"""
        async def handle_route(route, request):
            url = request.url
            method = request.method
            
            # Nur API-Requests loggen (nicht statische Assets)
            if self._is_api_request(url):
                endpoint = APIEndpoint(
                    method=method,
                    url=url,
                    path=urlparse(url).path,
                    headers=dict(request.headers),
                    is_auth_required="authorization" in str(request.headers).lower()
                )
                self.intercepted_requests.append(endpoint)
            
            # Request weiterleiten (nicht blockieren)
            await route.continue_()
        
        await self.page.route("**/*", handle_route)
    
    def _is_api_request(self, url: str) -> bool:
        """Erkenne API-Requests anhand von URL-Patterns"""
        api_patterns = [
            r"/api/",
            r"/v\d+/",
            r"/graphql",
            r"/rest/",
            r"\.json$",
            r"api\.",
        ]
        return any(re.search(pattern, url) for pattern in api_patterns)
    
    async def scrape_website(self, url: str, wait_for_js: bool = True, 
                            scroll_page: bool = True) -> Dict[str, Any]:
        """
        Hauptmethode: Scrape eine komplette Webseite.
        
        Args:
            url: Ziel-URL
            wait_for_js: Warte auf JavaScript-Rendering
            scroll_page: Scrolle durch die Seite für Lazy-Loading
        
        Returns:
            Vollständige Analyse der Webseite
        """
        self.base_url = url
        print(f"\n🔍 Starte Scraping: {url}")
        
        # Browser initialisieren
        await self._init_browser(headless=True)
        
        try:
            # Seite laden
            print("   📄 Lade Seite...")
            await self.page.goto(url, wait_until="networkidle")
            
            if wait_for_js:
                print("   ⏳ Warte auf JavaScript...")
                await asyncio.sleep(2)  # Warte auf React/Vue/Angular
            
            if scroll_page:
                print("   📜 Scrolle durch Seite...")
                await self._scroll_full_page()
            
            # Extraktion starten
            print("   🔍 Extrahiere Daten...")
            
            # 1. DOM-Struktur
            dom_data = await self._extract_dom_structure()
            print(f"   ✅ DOM: {len(dom_data['components'])} Komponenten")
            
            # 2. Design-System
            design_data = await self._extract_design_system()
            print(f"   ✅ Design: {len(design_data['colors'])} Farben")
            
            # 3. API-Endpoints
            api_data = self._get_intercepted_apis()
            print(f"   ✅ APIs: {len(api_data)} Endpoints")
            
            # 4. Meta-Daten
            meta_data = await self._extract_meta_data()
            
            # 5. Screenshots
            screenshot_path = await self._take_full_screenshot()
            
            # Ergebnis zusammenstellen
            result = {
                "url": url,
                "scraped_at": datetime.now().isoformat(),
                "dom_structure": dom_data,
                "design_system": design_data,
                "api_endpoints": api_data,
                "meta_data": meta_data,
                "screenshot": screenshot_path,
                "intercepted_requests": len(self.intercepted_requests),
                "summary": {
                    "total_components": len(dom_data['components']),
                    "total_apis": len(api_data),
                    "colors_found": len(design_data['colors']),
                    "has_react": self._detect_react(dom_data),
                    "has_vue": self._detect_vue(dom_data),
                    "framework": self._detect_framework(dom_data),
                }
            }
            
            print(f"\n✅ Scraping abgeschlossen!")
            print(f"   Komponenten: {result['summary']['total_components']}")
            print(f"   APIs: {result['summary']['total_apis']}")
            print(f"   Framework: {result['summary']['framework']}")
            
            return result
            
        except Exception as e:
            print(f"❌ Scraping-Fehler: {e}")
            return {"error": str(e), "url": url}
        
        finally:
            await self._cleanup()
    
    async def _extract_dom_structure(self) -> Dict[str, Any]:
        """Extrahiere komplette DOM-Struktur mit JavaScript-Evaluation"""
        dom_info = await self.page.evaluate("""() => {
            function extractElement(element, depth = 0) {
                if (depth > 10) return null; // Limit depth
                
                const computedStyle = window.getComputedStyle(element);
                const rect = element.getBoundingClientRect();
                
                const data = {
                    tag: element.tagName.toLowerCase(),
                    id: element.id || "",
                    className: element.className || "",
                    textContent: element.textContent?.substring(0, 100) || "",
                    attributes: {},
                    computedStyles: {
                        color: computedStyle.color,
                        backgroundColor: computedStyle.backgroundColor,
                        fontSize: computedStyle.fontSize,
                        fontFamily: computedStyle.fontFamily,
                        padding: computedStyle.padding,
                        margin: computedStyle.margin,
                        display: computedStyle.display,
                        position: computedStyle.position,
                    },
                    boundingBox: {
                        x: rect.x,
                        y: rect.y,
                        width: rect.width,
                        height: rect.height
                    },
                    isInteractive: element.onclick !== null || 
                                   element.tagName === 'BUTTON' ||
                                   element.tagName === 'A' ||
                                   element.tagName === 'INPUT',
                    childrenCount: element.children.length
                };
                
                // Extract attributes
                for (let attr of element.attributes) {
                    data.attributes[attr.name] = attr.value;
                }
                
                // Extract children (limit to first 20)
                if (element.children.length > 0 && depth < 5) {
                    data.children = Array.from(element.children)
                        .slice(0, 20)
                        .map(child => extractElement(child, depth + 1))
                        .filter(c => c !== null);
                }
                
                return data;
            }
            
            const body = document.body;
            const rootData = extractElement(body);
            
            // Detect layout patterns
            const hasHeader = !!document.querySelector('header, [class*="header"], [id*="header"]');
            const hasSidebar = !!document.querySelector('aside, [class*="sidebar"], [id*="sidebar"], nav');
            const hasFooter = !!document.querySelector('footer, [class*="footer"], [id*="footer"]');
            
            // Count components by type
            const buttons = document.querySelectorAll('button, [role="button"]').length;
            const inputs = document.querySelectorAll('input, textarea, select').length;
            const cards = document.querySelectorAll('[class*="card"]').length;
            const modals = document.querySelectorAll('[class*="modal"], [role="dialog"]').length;
            
            return {
                components: [rootData],
                layout: {
                    hasHeader,
                    hasSidebar,
                    hasFooter,
                    structure: hasSidebar ? 'sidebar-layout' : 'full-width'
                },
                counts: {
                    buttons,
                    inputs,
                    cards,
                    modals,
                    totalElements: document.querySelectorAll('*').length
                }
            };
        }""")
        
        return dom_info
    
    async def _extract_design_system(self) -> Dict[str, Any]:
        """Extrahiere Farben, Typography, Spacing aus CSS"""
        design_data = await self.page.evaluate("""() => {
            const colors = new Set();
            const fontSizes = new Set();
            const fontFamilies = new Set();
            const spacing = new Set();
            
            // Walk all elements
            const allElements = document.querySelectorAll('*');
            
            for (let el of allElements) {
                const style = window.getComputedStyle(el);
                
                // Colors
                const bgColor = style.backgroundColor;
                const textColor = style.color;
                const borderColor = style.borderColor;
                
                if (bgColor && bgColor !== 'rgba(0, 0, 0, 0)' && bgColor !== 'transparent') {
                    colors.add(bgColor);
                }
                if (textColor && textColor !== 'rgba(0, 0, 0, 0)') {
                    colors.add(textColor);
                }
                
                // Typography
                if (style.fontSize) fontSizes.add(style.fontSize);
                if (style.fontFamily) fontFamilies.add(style.fontFamily.split(',')[0].trim());
                
                // Spacing
                if (style.padding) spacing.add(style.padding);
                if (style.margin) spacing.add(style.margin);
                if (style.gap) spacing.add(style.gap);
            }
            
            // Detect CSS framework
            const hasTailwind = !!document.querySelector('[class*="tailwind"]') || 
                                 document.documentElement.classList.contains('tailwind');
            const hasBootstrap = !!document.querySelector('[class*="bootstrap"]') ||
                                  !!document.querySelector('[class*="container"]') ||
                                  !!document.querySelector('[class*="col-"]');
            const hasMaterial = !!document.querySelector('[class*="Mui"]');
            
            return {
                colors: Array.from(colors).slice(0, 20),
                typography: {
                    fontSizes: Array.from(fontSizes).slice(0, 10),
                    fontFamilies: Array.from(fontFamilies).slice(0, 5)
                },
                spacing: Array.from(spacing).slice(0, 10),
                cssFramework: hasTailwind ? 'tailwind' : hasBootstrap ? 'bootstrap' : hasMaterial ? 'material-ui' : 'custom',
                isDarkMode: document.documentElement.classList.contains('dark') ||
                           document.body.classList.contains('dark')
            };
        }""")
        
        return design_data
    
    async def _scroll_full_page(self):
        """Scrolle durch die gesamte Seite für Lazy-Loading"""
        await self.page.evaluate("""async () => {
            await new Promise((resolve) => {
                let totalHeight = 0;
                const distance = 100;
                const timer = setInterval(() => {
                    const scrollHeight = document.body.scrollHeight;
                    window.scrollBy(0, distance);
                    totalHeight += distance;
                    
                    if (totalHeight >= scrollHeight) {
                        clearInterval(timer);
                        resolve();
                    }
                }, 100);
            });
        }""")
        
        # Zurück zum Top scrollen
        await self.page.evaluate("window.scrollTo(0, 0)")
        await asyncio.sleep(0.5)
    
    def _get_intercepted_apis(self) -> List[Dict[str, Any]]:
        """Gibt alle intercepted API-Endpoints zurück"""
        return [
            {
                "method": ep.method,
                "path": ep.path,
                "url": ep.url,
                "is_auth_required": ep.is_auth_required,
                "headers": {k: v for k, v in ep.headers.items() if k.lower() in ['content-type', 'authorization']}
            }
            for ep in self.intercepted_requests
        ]
    
    async def _extract_meta_data(self) -> Dict[str, Any]:
        """Extrahiere Meta-Tags, Title, Description"""
        meta_data = await self.page.evaluate("""() => {
            return {
                title: document.title,
                description: document.querySelector('meta[name="description"]')?.content || '',
                viewport: document.querySelector('meta[name="viewport"]')?.content || '',
                ogTitle: document.querySelector('meta[property="og:title"]')?.content || '',
                ogDescription: document.querySelector('meta[property="og:description"]')?.content || '',
                canonical: document.querySelector('link[rel="canonical"]')?.href || '',
                favicon: document.querySelector('link[rel="icon"]')?.href || 
                         document.querySelector('link[rel="shortcut icon"]')?.href || ''
            };
        }""")
        return meta_data
    
    async def _take_full_screenshot(self) -> str:
        """Mache einen Screenshot der gesamten Seite"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"screenshot_{timestamp}.png"
        filepath = f"/tmp/{filename}"
        
        await self.page.screenshot(path=filepath, full_page=True)
        return filepath
    
    def _detect_react(self, dom_data: Dict) -> bool:
        """Erkenne React anhand von DOM-Mustern"""
        components = json.dumps(dom_data)
        return ('data-reactroot' in components or 
                'data-reactid' in components or
                '__react' in components or
                '_next' in components)  # Next.js
    
    def _detect_vue(self, dom_data: Dict) -> bool:
        """Erkenne Vue.js anhand von DOM-Mustern"""
        components = json.dumps(dom_data)
        return ('data-v-' in components or
                'vue' in components.lower())
    
    def _detect_framework(self, dom_data: Dict) -> str:
        """Erkenne das verwendete Framework"""
        if self._detect_react(dom_data):
            return "React"
        elif self._detect_vue(dom_data):
            return "Vue.js"
        elif 'angular' in json.dumps(dom_data).lower():
            return "Angular"
        elif 'svelte' in json.dumps(dom_data).lower():
            return "Svelte"
        else:
            return "Vanilla JS / Unknown"
    
    async def _cleanup(self):
        """Aufräumen: Browser schließen"""
        if self.browser:
            await self.browser.close()
        if hasattr(self, 'playwright'):
            await self.playwright.stop()
        print("🧹 Browser geschlossen")
    
    async def generate_react_code(self, analysis_result: Dict[str, Any]) -> Dict[str, str]:
        """
        Generiere React-Komponenten aus der Analyse.
        Dies ist eine vereinfachte Version - echte Code-Generierung
        würde ein komplexeres System benötigen.
        """
        components = []
        
        # Extrahiere Layout-Komponenten
        layout = analysis_result['dom_structure']['layout']
        design = analysis_result['design_system']
        
        # Generiere Header-Komponente (falls vorhanden)
        if layout.get('hasHeader'):
            header_code = self._generate_header_component(design)
            components.append({"name": "Header", "code": header_code})
        
        # Generiere Sidebar-Komponente (falls vorhanden)
        if layout.get('hasSidebar'):
            sidebar_code = self._generate_sidebar_component(design)
            components.append({"name": "Sidebar", "code": sidebar_code})
        
        # Generiere Layout-Komponente
        layout_code = self._generate_layout_component(layout, components)
        components.append({"name": "Layout", "code": layout_code})
        
        # Generiere Tailwind-Config
        tailwind_config = self._generate_tailwind_config(design)
        
        return {
            "components": components,
            "tailwind_config": tailwind_config,
            "app_entry": self._generate_app_entry(components)
        }
    
    def _generate_header_component(self, design: Dict) -> str:
        """Generiere Header React-Komponente"""
        colors = design.get('colors', [])
        primary = colors[0] if colors else '#3B82F6'
        
        return f'''"use client";
import React from 'react';

export function Header() {{
  return (
    <header className="w-full h-16 bg-[{primary}] text-white flex items-center px-4 shadow-md">
      <div className="flex-1">
        <h1 className="text-xl font-bold">App Header</h1>
      </div>
      <nav className="flex gap-4">
        <a href="/" className="hover:opacity-80">Home</a>
        <a href="/about" className="hover:opacity-80">About</a>
      </nav>
    </header>
  );
}}'''
    
    def _generate_sidebar_component(self, design: Dict) -> str:
        """Generiere Sidebar React-Komponente"""
        return '''"use client";
import React from 'react';

export function Sidebar() {
  return (
    <aside className="w-64 h-full bg-gray-100 border-r border-gray-200 p-4">
      <nav className="flex flex-col gap-2">
        <a href="/" className="p-2 rounded hover:bg-gray-200">Dashboard</a>
        <a href="/settings" className="p-2 rounded hover:bg-gray-200">Settings</a>
        <a href="/profile" className="p-2 rounded hover:bg-gray-200">Profile</a>
      </nav>
    </aside>
  );
}'''
    
    def _generate_layout_component(self, layout: Dict, components: List[Dict]) -> str:
        """Generiere Layout-Komponente"""
        has_header = any(c['name'] == 'Header' for c in components)
        has_sidebar = any(c['name'] == 'Sidebar' for c in components)
        
        imports = []
        if has_header:
            imports.append('import { Header } from "./Header";')
        if has_sidebar:
            imports.append('import { Sidebar } from "./Sidebar";')
        
        return f'''"use client";
import React from 'react';
{chr(10).join(imports)}

export function Layout({{ children }}: {{ children: React.ReactNode }}) {{
  return (
    <div className="min-h-screen flex flex-col">
      {has_header and '<Header />'}
      <div className="flex flex-1">
        {has_sidebar and '<Sidebar />'}
        <main className="flex-1 p-6">
          {{children}}
        </main>
      </div>
    </div>
  );
}}'''
    
    def _generate_tailwind_config(self, design: Dict) -> str:
        """Generiere Tailwind-Config"""
        colors = design.get('colors', [])
        color_entries = []
        for i, color in enumerate(colors[:5]):
            color_entries.append(f'        primary{i+1}: "{color}"')
        
        return f'''/** @type {{import('tailwindcss').Config}} */
module.exports = {{
  content: [
    "./src/**/*/{{js,ts,jsx,tsx}}",
  ],
  theme: {{
    extend: {{
      colors: {{
{chr(10).join(color_entries)}
      }},
    }},
  }},
  plugins: [],
}}'''
    
    def _generate_app_entry(self, components: List[Dict]) -> str:
        """Generiere App-Entry-Point"""
        return '''"use client";
import React from 'react';
import { Layout } from "./components/Layout";

export default function App() {
  return (
    <Layout>
      <h1 className="text-2xl font-bold">Welcome to Your App</h1>
      <p className="mt-4 text-gray-600">Start building here...</p>
    </Layout>
  );
}'''


async def demo():
    """Demo des WebScraperAgents"""
    print("=" * 60)
    print("🕷️  WebScraperAgent Demo")
    print("=" * 60)
    
    # Prüfe ob Playwright installiert ist
    try:
        import playwright
        print("✅ Playwright gefunden")
    except ImportError:
        print("❌ Playwright nicht installiert!")
        print("\nInstalliere mit:")
        print("  pip install playwright")
        print("  playwright install chromium")
        return
    
    agent = WebScraperAgent()
    
    # Test mit einer einfachen Seite
    test_url = "https://example.com"  # Einfache Test-Seite
    
    print(f"\n🔍 Scrape: {test_url}")
    
    try:
        result = await agent.scrape_website(test_url, wait_for_js=False, scroll_page=False)
        
        if "error" in result:
            print(f"❌ Fehler: {result['error']}")
        else:
            print("\n📊 Ergebnis:")
            print(f"   Framework: {result['summary']['framework']}")
            print(f"   Komponenten: {result['summary']['total_components']}")
            print(f"   APIs: {result['summary']['total_apis']}")
            print(f"   Farben: {result['summary']['colors_found']}")
            
            # Speichere Ergebnis
            output_file = "/tmp/scrape_result.json"
            with open(output_file, "w") as f:
                json.dump(result, f, indent=2, default=str)
            print(f"\n💾 Ergebnis gespeichert: {output_file}")
            
            # Generiere React-Code
            print("\n⚛️  Generiere React-Komponenten...")
            react_code = await agent.generate_react_code(result)
            print(f"   Generiert: {len(react_code['components'])} Komponenten")
            
    except Exception as e:
        print(f"❌ Demo-Fehler: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    asyncio.run(demo())
