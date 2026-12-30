#!/usr/bin/env python3
"""
Deploy Chatbubble to all Streamlit pages
Automated integration script
"""

import sys
from pathlib import Path
from typing import List, Dict

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Pages to integrate
TARGET_PAGES = [
    "pages/ai_production_dashboard.py",
    "pages/ai_agents.py", 
    "pages/agentic_lab_dashboard.py",
    "pages/orchestrator_chat.py",
    "pages/supervisor_dashboard.py",
    "pages/navigation_hub.py",
    "pages/harvester_dashboard.py",
    "pages/learning.py"
]

# Integration template
INTEGRATION_TEMPLATE = '''
# Add Developer Chatbubble
try:
    from src.ui.chatbubble_integration import add_chatbubble_to_page, inject_global_styles
except ImportError:
    add_chatbubble_to_page = None
    inject_global_styles = None
'''

# Footer integration template
FOOTER_TEMPLATE = '''
# Add Developer Chatbubble
if inject_global_styles:
    inject_global_styles()

if add_chatbubble_to_page:
    add_chatbubble_to_page("{page_name}")
'''

def integrate_chatbubble(page_path: str) -> bool:
    """Integrate chatbubble into a single page"""
    try:
        page_file = PROJECT_ROOT / page_path
        
        if not page_file.exists():
            print(f"Page not found: {page_path}")
            return False
        
        # Read current content
        with open(page_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if already integrated
        if 'add_chatbubble_to_page' in content:
            print(f"Already integrated: {page_path}")
            return True
        
        # Find import section
        lines = content.split('\n')
        import_inserted = False
        footer_inserted = False
        
        # Insert imports after existing imports
        for i, line in enumerate(lines):
            if line.startswith('import streamlit') and not import_inserted:
                lines.insert(i + 1, INTEGRATION_TEMPLATE)
                import_inserted = True
                break
        
        # Insert chatbubble call before footer or at end
        for i, line in enumerate(lines):
            if ('st.markdown("---"' in line or '# Footer' in line) and not footer_inserted:
                page_name = Path(page_path).stem
                lines.insert(i, FOOTER_TEMPLATE.format(page_name=page_name))
                footer_inserted = True
                break
        
        # If no footer found, add at end
        if not footer_inserted:
            page_name = Path(page_path).stem
            lines.append(FOOTER_TEMPLATE.format(page_name=page_name))
        
        # Write updated content
        with open(page_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        print(f"Successfully integrated: {page_path}")
        return True
        
    except Exception as e:
        print(f"Error integrating {page_path}: {e}")
        return False

def main():
    """Deploy chatbubble to all target pages"""
    print("Deploying Developer Chatbubble to all pages...")
    print("=" * 50)
    
    success_count = 0
    total_count = len(TARGET_PAGES)
    
    for page_path in TARGET_PAGES:
        if integrate_chatbubble(page_path):
            success_count += 1
    
    print("=" * 50)
    print(f"Deployment complete: {success_count}/{total_count} pages integrated")
    
    if success_count == total_count:
        print("All pages successfully integrated!")
    else:
        print("Some pages failed. Check logs above.")
    
    print("\nNext steps:")
    print("1. Restart all Streamlit servers")
    print("2. Test chatbubble functionality")
    print("3. Verify feedback API is running on port 8000")
    print("4. Check feedback dashboard on port 8508")

if __name__ == "__main__":
    main()
