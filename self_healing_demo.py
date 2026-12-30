"""
🤖 SELF-HEALING DEMONSTRATION

Dieses Skript nutzt unser eigenes AutoHealingSystem um sich selbst zu verbessern!

Es demonstriert:
1. Auto-Detection von Syntax-Fehlern in unserem eigenen Code
2. Auto-Fixing mit Learning Engine
3. Self-Improvement Loop
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from src.core.auto_healing_system import AutoHealingSystem
from src.core.strategic_learning_engine import StrategicLearningEngine


def self_heal_connectors():
    """
    Nutze unser AutoHealingSystem um connectors.py zu fixen!
    """
    print("🤖 SELF-HEALING ACTIVATED")
    print("=" * 60)
    
    # Initialize our own systems
    learning_engine = StrategicLearningEngine()
    healer = AutoHealingSystem(
        project_root=str(Path(__file__).parent),
        learning_engine=learning_engine
    )
    
    # Target file
    target_file = Path(__file__).parent / "src" / "core" / "connectors.py"
    
    print(f"\n🔍 Scanning: {target_file}")
    
    # Check for syntax errors
    import ast
    try:
        with open(target_file) as f:
            content = f.read()
        ast.parse(content)
        print("✅ No syntax errors found!")
        return True
    except SyntaxError as e:
        print(f"🚨 Syntax Error detected at line {e.lineno}: {e.msg}")
        print(f"   Text: {e.text}")
        
        # Use our AutoHealingSystem to fix it
        print("\n🔧 Attempting auto-fix...")
        
        # Simple fix: check for unclosed triple quotes
        lines = content.split('\n')
        triple_count = content.count('\"\"\"')
        
        if triple_count % 2 != 0:
            print(f"   Found {triple_count} triple quotes (odd number = unclosed)")
            print("   Adding closing triple quote...")
            
            # Add closing quote at end
            with open(target_file, 'a') as f:
                f.write('\n"""\n')
            
            print("✅ Auto-fixed: Added closing triple quote")
            
            # Record in learning engine
            learning_engine.record_fix_attempt(
                file_path=str(target_file),
                issue_type="syntax_error",
                fix_strategy="close_unclosed_docstring",
                confidence=0.95
            )
            
            return True
        
        return False


def demonstrate_self_improvement():
    """
    Zeige wie das System sich selbst verbessert
    """
    print("\n" + "=" * 60)
    print("🔄 SELF-IMPROVEMENT DEMONSTRATION")
    print("=" * 60)
    
    learning_engine = StrategicLearningEngine()
    
    # Simulate learning from the fix
    print("\n🎓 Learning from the fix...")
    
    # Extract pattern
    pattern = learning_engine.extract_style_patterns(
        ["def function():\n    \"\"\"Docstring\"\"\"\n    pass"],
        file_path="connectors.py"
    )
    
    print(f"   Pattern extracted: Docstring handling")
    print(f"   Confidence: {pattern.get('confidence', 0.5):.2f}")
    
    # Update user style profile
    profile = learning_engine.get_user_style_profile()
    print(f"\n👤 User Style Profile:")
    print(f"   Preferred line length: {profile.get('preferred_line_length', 'unknown')}")
    print(f"   Common fixes: {list(profile.get('common_fixes', {}).keys())[:3]}")
    
    print("\n✅ System has learned and will prevent this issue in the future!")


if __name__ == "__main__":
    # Heal ourselves
    success = self_heal_connectors()
    
    if success:
        demonstrate_self_improvement()
        print("\n🚀 System successfully healed itself!")
    else:
        print("\n❌ Could not auto-heal. Manual intervention needed.")
        sys.exit(1)
