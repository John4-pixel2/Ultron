#!/usr/bin/env python3
"""
NoteGPT Clone Scraper - Scrape and clone notegpt.io functionality
"""
import asyncio
import json
import sys
import os
from pathlib import Path

# Add our web scraper agent to path
sys.path.append(str(Path(__file__).parent / "hybrid-deployment" / "clone-engine" / "web-scraper-agent"))

from web_scraper_agent import WebScraperAgent

async def scrape_notegpt():
    """Scrape notegpt.io and generate clone code"""
    print("🕷️  Starting NoteGPT.io scraping...")
    
    agent = WebScraperAgent()
    
    # Scrape the main page first
    print("📄 Scraping notegpt.io main page...")
    main_result = await agent.scrape_website(
        url="https://notegpt.io",
        wait_for_js=True,
        scroll_page=True
    )
    
    # Save main page analysis
    with open("notegpt_main_analysis.json", "w", encoding="utf-8") as f:
        json.dump(main_result, f, indent=2, ensure_ascii=False)
    
    print(f"✅ Main page scraped: {main_result['summary']['total_components']} components")
    print(f"🎨 Design System: {len(main_result['design_system']['colors'])} colors")
    print(f"🔗 APIs: {main_result['summary']['total_apis']} endpoints")
    
    # Generate React code for main page
    print("⚛️  Generating React components...")
    react_code = await agent.generate_react_code(main_result)
    
    # Save generated code
    output_dir = Path("notegpt_clone")
    output_dir.mkdir(exist_ok=True)
    
    # Create package.json
    package_json = {
        "name": "notegpt-clone",
        "version": "1.0.0",
        "description": "NoteGPT.io clone generated with WebScraperAgent",
        "main": "index.js",
        "scripts": {
            "dev": "next dev",
            "build": "next build",
            "start": "next start",
            "lint": "next lint"
        },
        "dependencies": {
            "next": "^14.0.0",
            "react": "^18.0.0",
            "react-dom": "^18.0.0",
            "tailwindcss": "^3.0.0",
            "autoprefixer": "^10.0.0",
            "postcss": "^8.0.0",
            "lucide-react": "^0.263.1"
        },
        "devDependencies": {
            "@types/node": "^20.0.0",
            "@types/react": "^18.0.0",
            "@types/react-dom": "^18.0.0",
            "eslint": "^8.0.0",
            "eslint-config-next": "^14.0.0",
            "typescript": "^5.0.0"
        }
    }
    
    with open(output_dir / "package.json", "w") as f:
        json.dump(package_json, f, indent=2)
    
    # Create components directory
    components_dir = output_dir / "src" / "components"
    components_dir.mkdir(parents=True, exist_ok=True)
    
    # Save generated components
    for component in react_code['components']:
        component_name = component['name']
        component_code = component['code']
        file_path = components_dir / f"{component_name}.tsx"
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(component_code)
        print(f"💾 Created: {file_path}")
    
    # Save Tailwind config
    tailwind_config = react_code.get('tailwind_config', {
        "theme": {"extend": {}},
        "plugins": []
    })
    
    with open(output_dir / "tailwind.config.js", "w") as f:
        f.write(f"/** @type {{import('tailwindcss').Config}} */\n")
        f.write(f"module.exports = {json.dumps(tailwind_config, indent=2)};\n")
    
    # Create main app file
    component_imports = []
    component_usage = []
    
    for component in react_code['components']:
        component_name = component['name']
        component_import = f"import {{ {component_name} }} from './components/{component_name}';"
        component_imports.append(component_import)
        component_usage.append(f"              <{component_name} />")
    
    app_content = f'''{chr(10).join(component_imports)}
import './globals.css';

export default function Home() {{
  return (
    <div className="min-h-screen bg-gray-50">
      {chr(10).join(component_usage)}
      <main className="flex-1 p-6">
            <div className="max-w-4xl mx-auto">
              <h1 className="text-3xl font-bold text-gray-900 mb-6">
                NoteGPT Clone
              </h1>
              <div className="bg-white rounded-lg shadow-sm p-6">
                <p className="text-gray-600">
                  This is a functional clone of notegpt.io generated with WebScraperAgent.
                </p>
                <div className="mt-4 p-4 bg-green-50 rounded-lg">
                  <p className="text-green-800">
                    ✅ Successfully scraped and cloned from notegpt.io
                  </p>
                  <p className="text-green-600 text-sm mt-1">
                    Generated {len(react_code['components'])} React components
                  </p>
                </div>
              </div>
            </div>
          </main>
        </div>
      </div>
    </Layout>
  );
}}
'''
    
    with open(output_dir / "src" / "page.tsx", "w") as f:
        f.write(app_content)
    
    # Create globals.css
    globals_css = f'''@tailwind base;
@tailwind components;
@tailwind utilities;

/* Custom colors from notegpt.io */
{chr(10).join([f"@layer theme {{ --color-{color.replace('#', '')}: {color}; }}" for color in main_result['design_system']['colors'][:5]])}

body {{
  font-family: {main_result['design_system']['typography'].get('fontFamily', 'system-ui, -apple-system, sans-serif')};
}}
'''
    
    with open(output_dir / "src" / "globals.css", "w") as f:
        f.write(globals_css)
    
    # Create README
    readme_content = f'''# NoteGPT.io Clone

A functional clone of [notegpt.io](https://notegpt.io) generated with WebScraperAgent.

## Features

- **{main_result['summary']['total_components']} React Components** scraped from original
- **{len(main_result['design_system']['colors'])} Design Colors** extracted
- **{main_result['summary']['total_apis']} API Endpoints** identified
- **Tailwind CSS** configuration
- **Next.js 14** setup

## Quick Start

```bash
# Install dependencies
npm install

# Run development server
npm run dev

# Build for production
npm run build
```

## Generated Components

{chr(10).join([f"- `{comp['name']}`" for comp in react_code['components']])}

## Design System

### Colors
{chr(10).join([f"- {color}" for color in main_result['design_system']['colors'][:10]])}

### Typography
- Font Family: {main_result['design_system']['typography'].get('fontFamily', 'system-ui')}
- Font Sizes: {", ".join(main_result['design_system']['typography'].get('fontSizes', ['16px']))}

## API Endpoints Found

{chr(10).join([f"- {api['method']} {api['url']}" for api in main_result['api_endpoints'][:5]])}

---

*Generated with WebScraperAgent on {main_result['scraped_at']}*
'''
    
    with open(output_dir / "README.md", "w") as f:
        f.write(readme_content)
    
    print(f"\n🎉 NoteGPT Clone created successfully!")
    print(f"📁 Output directory: {output_dir.absolute()}")
    print(f"📦 Components: {len(react_code['components'])}")
    print(f"🎨 Colors extracted: {len(main_result['design_system']['colors'])}")
    print(f"🔗 APIs found: {len(main_result['api_endpoints'])}")
    
    return main_result, react_code

if __name__ == "__main__":
    try:
        result = asyncio.run(scrape_notegpt())
        print("\n✅ Scraping completed successfully!")
    except Exception as e:
        print(f"\n❌ Error during scraping: {e}")
        sys.exit(1)
