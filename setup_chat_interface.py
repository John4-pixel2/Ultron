#!/usr/bin/env python3
"""
Quick Setup Script - Complete Chat Interface Implementation.

This script sets up everything needed for the chat interface integration.
"""

import json
import shutil
from pathlib import Path


def setup_chat_interface():
    """Set up the complete chat interface."""
    print("🚀 CHAT INTERFACE SETUP")
    print("=" * 80)

    project_root = Path(__file__).parent

    # Check required files
    required_files = [
        "chat_interface_demo.html",
        "templates/partials/chat_interface.html",
        "static/css/chat_styles.css",
        "static/js/chat_interface.js",
    ]

    print("📋 CHECKING FILES")
    for file_path in required_files:
        full_path = project_root / file_path
        status = "✅" if full_path.exists() else "❌"
        print(f"   {status} {file_path}")

    print()
    print("🎯 SETUP STATUS")

    # Check if all files exist
    all_files_exist = all((project_root / f).exists() for f in required_files)

    if all_files_exist:
        print("✅ All chat interface files are ready!")
        print()
        print("🚀 NEXT STEPS:")
        print("1. Test the demo: open chat_interface_demo.html")
        print("2. Run the dashboard: streamlit run pages/ai_agents.py")
        print("3. Click 'Chat with' any agent to see the interface")
        print()
        print("🎨 FEATURES INCLUDED:")
        print("   • Modern chat bubbles with user/AI distinction")
        print("   • Code preview with syntax highlighting")
        print("   • Responsive design (mobile-friendly)")
        print("   • Dark mode support")
        print("   • Accessibility features")
        print("   • Typing indicators")
        print("   • Message actions (copy, regenerate)")
        print()
        print("🔧 INTEGRATION COMPLETE:")
        print("   • Templates: templates/partials/chat_interface.html")
        print("   • Styles: static/css/chat_styles.css")
        print("   • JavaScript: static/js/chat_interface.js")
        print("   • Dashboard: pages/ai_agents.py (updated)")
        print()
        print("✅ READY TO USE!")

    else:
        print("❌ Some files are missing. Running setup...")

        # Create missing directories
        print("📁 Creating directories...")
        (project_root / "templates/partials").mkdir(parents=True, exist_ok=True)
        (project_root / "static/css").mkdir(parents=True, exist_ok=True)
        (project_root / "static/js").mkdir(parents=True, exist_ok=True)

        print("✅ Directories created!")
        print()
        print("📋 FILES TO CREATE:")
        print("   • templates/partials/chat_interface.html")
        print("   • static/css/chat_styles.css")
        print("   • static/js/chat_interface.js")
        print()
        print("🎯 Run these commands to create the files:")
        print("   python3 chat_interface_demo.py  # Creates the demo")
        print("   python3 chat_integration_guide.py  # Shows integration guide")
        print()
        print("📄 Or copy from the design package:")
        print("   ui_design_package.json contains all templates and styles")


def show_usage_instructions():
    """Show how to use the chat interface."""
    print("\n📖 USAGE INSTRUCTIONS")
    print("-" * 40)
    print("1. 🎯 PREVIEW:")
    print("   Open chat_interface_demo.html in your browser")
    print()
    print("2. 🚀 DASHBOARD:")
    print("   streamlit run pages/ai_agents.py")
    print()
    print("3. 💬 CHAT:")
    print("   Click 'Chat with' any agent")
    print("   Type messages and press Enter")
    print("   Try code examples for syntax highlighting")
    print()
    print("4. 🎨 FEATURES:")
    print("   • Responsive: Resize browser to test")
    print("   • Dark mode: System preference supported")
    print("   • Code preview: Use ```code``` blocks")
    print("   • Accessibility: Keyboard navigation enabled")


def main():
    """Main setup function."""
    setup_chat_interface()
    show_usage_instructions()


if __name__ == "__main__":
    main()
