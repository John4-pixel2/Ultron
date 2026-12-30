# WebScraperAgent - Real Browser Automation

## Features
- **Live DOM Extraction**: Uses Playwright to scrape real websites
- **Design System Detection**: Extracts colors, typography, spacing automatically
- **API Interception**: Captures XHR/fetch requests to reverse-engineer APIs
- **React Code Generation**: Generates React components from scraped designs
- **Screenshot Capture**: Full-page screenshots for visual reference

## Installation

```bash
# Install Playwright
pip install playwright

# Install browser binaries
playwright install chromium
```

## Quick Start

```python
import asyncio
from web_scraper_agent import WebScraperAgent

async def main():
    agent = WebScraperAgent()
    
    # Scrape any website
    result = await agent.scrape_website(
        url="https://example.com",
        wait_for_js=True,
        scroll_page=True
    )
    
    print(f"Found {result['summary']['total_components']} components")
    print(f"Framework: {result['summary']['framework']}")
    print(f"APIs: {result['summary']['total_apis']}")
    
    # Generate React code
    react_code = await agent.generate_react_code(result)
    print(f"Generated {len(react_code['components'])} components")

asyncio.run(main())
```

## Architecture

```
┌─────────────────┐     ┌──────────────────┐     ┌─────────────────┐
│  Playwright     │────▶│  WebScraperAgent │────▶│  Analysis       │
│  Browser        │     │                  │     │  Engine         │
└─────────────────┘     └──────────────────┘     └─────────────────┘
        │                        │                        │
        ▼                        ▼                        ▼
   Opens URL              Extracts DOM               Detects Patterns
   Executes JS            Analyzes CSS             Maps APIs
   Scrolls Page           Intercepts Requests      Generates Code
```

## Output Format

```json
{
  "url": "https://example.com",
  "scraped_at": "2026-01-01T12:00:00",
  "dom_structure": {
    "components": [...],
    "layout": {"hasHeader": true, "hasSidebar": false},
    "counts": {"buttons": 5, "inputs": 3, "cards": 2}
  },
  "design_system": {
    "colors": ["#3B82F6", "#10B981", "#F59E0B"],
    "typography": {"fontSizes": ["16px", "20px", "24px"]},
    "cssFramework": "tailwind"
  },
  "api_endpoints": [
    {"method": "GET", "path": "/api/users", "is_auth_required": true}
  ],
  "summary": {
    "framework": "React",
    "total_components": 45,
    "total_apis": 8
  }
}
```

## Generated React Code

```tsx
// Header.tsx
"use client";
export function Header() {
  return (
    <header className="w-full h-16 bg-blue-500 text-white flex items-center px-4">
      <h1 className="text-xl font-bold">App Header</h1>
    </header>
  );
}

// Layout.tsx
"use client";
export function Layout({ children }) {
  return (
    <div className="min-h-screen flex flex-col">
      <Header />
      <main className="flex-1 p-6">{children}</main>
    </div>
  );
}
```

## Limitations
- Requires Playwright and browser binaries
- Some sites block automation (use stealth mode for production)
- Complex SPAs may need custom wait logic
- Code generation is template-based (not AI-powered yet)

## Next Steps
- [ ] Add stealth mode to avoid detection
- [ ] AI-powered code generation with GPT-4
- [ ] Support for Vue/Angular code generation
- [ ] Component library export (Storybook)
