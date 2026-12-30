"""
📸 Playwright Screenshot Test für Dashboard

Testet:
1. Dashboard startet
2. Discovery Tab ist sichtbar
3. Screenshot wird gespeichert
"""

import asyncio
import subprocess
import time
import sys
from pathlib import Path

# Playwright import
from playwright.async_api import async_playwright


async def test_dashboard_screenshot():
    """
    🧪 Test: Dashboard Screenshot mit Discovery Tab
    """
    print("📸 Dashboard Screenshot Test")
    print("=" * 50)
    
    # 1. Starte Dashboard im Hintergrund
    print("\n1️⃣ Starting Streamlit Dashboard...")
    
    dashboard_path = Path(__file__).parent.parent.parent / "research_lab" / "dashboard.py"
    project_root = Path(__file__).parent.parent.parent
    
    # Finde Python (versuche verschiedene Pfade)
    python_path = project_root / ".venv" / "bin" / "python"
    if not python_path.exists():
        python_path = Path("python3")  # Fallback
    
    process = subprocess.Popen(
        [str(python_path), "-m", "streamlit", "run", str(dashboard_path), 
         "--server.port=8503", "--server.headless=true"],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        cwd=project_root
    )
    
    # Warte auf Startup
    print("   ⏳ Waiting for dashboard to start (5s)...")
    time.sleep(5)
    
    try:
        # 2. Playwright Screenshot
        print("\n2️⃣ Capturing Screenshot with Playwright...")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            
            # Öffne Dashboard
            await page.goto("http://localhost:8503", wait_until="networkidle")
            print("   ✅ Dashboard loaded")
            
            # Warte auf Sidebar-Element (zeigt dass es geladen ist)
            await page.wait_for_selector("text=Forschungsbereiche", timeout=10000)
            print("   ✅ Sidebar detected")
            
            # Klicke auf BrowserUse Learning
            await page.click("text=🎓 BrowserUse Learning")
            print("   ✅ Clicked BrowserUse Learning")
            
            # Warte kurz für Animation
            await asyncio.sleep(2)
            
            # Screenshot vom Discovery Tab
            discovery_tab = await page.query_selector("text=🔍 Discovery")
            
            if discovery_tab:
                print("   ✅ Discovery Tab FOUND!")
                
                # Klicke auf Discovery Tab
                await discovery_tab.click()
                await asyncio.sleep(1)
                
                # Screenshot vom aktiven Tab
                screenshot_path = Path(__file__).parent.parent.parent / "test_results" / "dashboard_discovery_tab.png"
                screenshot_path.parent.mkdir(exist_ok=True)
                
                await page.screenshot(path=str(screenshot_path), full_page=False)
                print(f"   📸 Screenshot saved: {screenshot_path}")
                
                # Prüfe Inhalt
                content = await page.content()
                has_discovery_ui = "Discovery Mode" in content
                has_analyze_button = "Seite analysieren" in content or "Analyze" in content
                
                print(f"\n📊 Results:")
                print(f"   - Discovery Tab visible: ✅")
                print(f"   - Discovery UI loaded: {'✅' if has_discovery_ui else '❌'}")
                print(f"   - Analyze button present: {'✅' if has_analyze_button else '❌'}")
                
                return True
            else:
                print("   ❌ Discovery Tab NOT FOUND")
                
                # Trotzdem Screenshot für Debug
                screenshot_path = Path(__file__).parent.parent.parent / "test_results" / "dashboard_debug.png"
                await page.screenshot(path=str(screenshot_path), full_page=True)
                print(f"   📸 Debug screenshot: {screenshot_path}")
                
                return False
            
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        return False
        
    finally:
        # Cleanup
        print("\n3️⃣ Cleanup...")
        process.terminate()
        try:
            process.wait(timeout=5)
        except:
            process.kill()
        print("   ✅ Dashboard stopped")


if __name__ == "__main__":
    result = asyncio.run(test_dashboard_screenshot())
    
    print("\n" + "=" * 50)
    if result:
        print("✅ TEST PASSED: Discovery Tab is working!")
    else:
        print("❌ TEST FAILED: Discovery Tab not found")
    
    sys.exit(0 if result else 1)
