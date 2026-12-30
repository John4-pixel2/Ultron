#!/usr/bin/env python3
"""
Deploy Advanced Chatbubble to all Streamlit pages
Automated integration script for Browser AI and Imagine features
"""

import sys
from pathlib import Path
from typing import List, Dict

# Add project root to path
PROJECT_ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

# Pages to integrate with Advanced Chatbubble
TARGET_PAGES = {
    "pages/ai_production_dashboard.py": 8501,
    "pages/modern_master_sommelier_streamlit.py": 8502,
    "pages/ai_agents.py": 8503,
    "pages/feedback_dashboard.py": 8508,
    # Add more pages as needed
}

# Advanced integration template
ADVANCED_INTEGRATION_IMPORT = '''
# Add Advanced Chatbubble
try:
    from src.ui.advanced_chatbubble_system import port_chatbubble_manager
except ImportError:
    port_chatbubble_manager = None
'''

ADVANCED_INTEGRATION_CALL = '''
# Add Advanced Chatbubble (Port {port})
if port_chatbubble_manager:
    try:
        advanced_chatbubble = port_chatbubble_manager.get_chatbubble({port})
        chatbubble_html = advanced_chatbubble.render_advanced_chatbubble_html()
        st.markdown(chatbubble_html, unsafe_allow_html=True)
    except Exception as e:
        st.sidebar.info(f"Advanced Chatbubble unavailable: {{e}}")
'''

def integrate_advanced_chatbubble(page_path: str, port: int) -> bool:
    """Integrate advanced chatbubble into a single page"""
    try:
        page_file = PROJECT_ROOT / page_path
        
        if not page_file.exists():
            print(f"Page not found: {page_path}")
            return False
        
        # Read current content
        with open(page_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if already integrated
        if 'port_chatbubble_manager' in content:
            print(f"Already integrated: {page_path}")
            return True
        
        # Find import section
        lines = content.split('\n')
        import_inserted = False
        call_inserted = False
        
        # Insert imports after existing imports
        for i, line in enumerate(lines):
            if line.startswith('import streamlit') and not import_inserted:
                lines.insert(i + 1, ADVANCED_INTEGRATION_IMPORT)
                import_inserted = True
                break
        
        # Insert chatbubble call at the end
        for i, line in enumerate(lines):
            if line.strip().startswith('st.sidebar.info') and not call_inserted:
                lines.insert(i + 2, ADVANCED_INTEGRATION_CALL.format(port=port))
                call_inserted = True
                break
        
        # If no sidebar info found, add at end
        if not call_inserted:
            lines.append(ADVANCED_INTEGRATION_CALL.format(port=port))
        
        # Write updated content
        with open(page_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))
        
        print(f"Successfully integrated: {page_path} (Port {port})")
        return True
        
    except Exception as e:
        print(f"Error integrating {page_path}: {e}")
        return False

def main():
    """Deploy advanced chatbubble to all target pages"""
    print("Deploying Advanced Chatbubble to all pages...")
    print("=" * 60)
    
    success_count = 0
    total_count = len(TARGET_PAGES)
    
    for page_path, port in TARGET_PAGES.items():
        if integrate_advanced_chatbubble(page_path, port):
            success_count += 1
    
    print("=" * 60)
    print(f"Deployment complete: {success_count}/{total_count} pages integrated")
    
    if success_count == total_count:
        print("All pages successfully integrated!")
    else:
        print("Some pages failed. Check logs above.")
    
    print("\nNext steps:")
    print("1. Restart all Streamlit servers")
    print("2. Test advanced chatbubble functionality")
    print("3. Verify Element Recognition works")
    print("4. Test Imagine Drag & Drop features")
    print("5. Check API connectivity on ports 8000 and 8001")

if __name__ == "__main__":
    main()
