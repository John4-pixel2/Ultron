#!/usr/bin/env python3
"""
🚀 Learn Deployment Skills Through Sandbox Practice
AIOS Layer 4: Automate - Learn by doing, measure by testing
"""

import sys
import os
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from sandbox.knowledge_skills import SandboxKnowledgeGainer

def main():
    """Main learning session"""
    print("🧠 Starting Sandbox Knowledge Skill-Gaining Session")
    print("=" * 60)
    
    # Initialize knowledge gainer
    kg = SandboxKnowledgeGainer()
    
    # Load previous knowledge if exists
    knowledge_file = project_root / "sandbox" / "learned_skills.json"
    if knowledge_file.exists():
        kg.load_knowledge(str(knowledge_file))
        print(f"📚 Loaded previous knowledge from {knowledge_file}")
    
    # Get current learning status
    summary = kg.get_learning_summary()
    print(f"\n📊 Current Learning Status:")
    print(f"   Total Skills: {summary['total_skills']}")
    print(f"   Competent Skills: {summary['skill_distribution']['competent']}")
    print(f"   Practicing Skills: {summary['skill_distribution']['practicing']}")
    print(f"   Ready for Production: {'✅' if summary['ready_for_production'] else '❌'}")
    
    # Focus on critical deployment skills first
    critical_skills = [
        "telegram_bot_deployment",
        "virtual_environment_management", 
        "dependency_testing",
        "system_integration"
    ]
    
    # Focus on agentic toolkit validation
    agentic_toolkit_skills = [
        "agentic_toolkit_swarm",
        "agentic_toolkit_healing",
        "agentic_toolkit_dx",
        "agentic_toolkit_testing",
        "agentic_toolkit_cli"
    ]
    
    print(f"\n🎯 Practicing Critical Skills:")
    
    for skill_name in critical_skills:
        if skill_name in kg.skills:
            skill = kg.skills[skill_name]
            print(f"\n--- Learning: {skill.name} ---")
            print(f"Current Level: {skill.level.value}")
            print(f"Description: {skill.description}")
            
            # Practice the skill
            result = kg.practice_skill(skill_name)
            
            test_result = result.get('test_result', {})
            practice_success = test_result.get('success') if test_result else False
            
            print(f"Practice Result: {'✅ Success' if practice_success else '🔄 Needs More Practice'}")
            
            # Show evidence
            if skill.mastery_evidence:
                print("Evidence:")
                for evidence in skill.mastery_evidence[-3:]:  # Show last 3 pieces
                    print(f"  {evidence}")
    
    print(f"\n🧪 Validating Agentic Toolkit Components:")
    
    for skill_name in agentic_toolkit_skills:
        if skill_name in kg.skills:
            skill = kg.skills[skill_name]
            print(f"\n--- Validating: {skill.name} ---")
            print(f"Current Level: {skill.level.value}")
            print(f"Description: {skill.description}")
            
            # Practice the skill
            result = kg.practice_skill(skill_name)
            
            test_result = result.get('test_result', {})
            practice_success = test_result.get('success') if test_result else False
            
            print(f"Validation Result: {'✅ Component Validated' if practice_success else '❌ Component Needs Work'}")
            
            if test_result and test_result.get('next_step'):
                print(f"Next Step: {test_result['next_step']}")
            
            # Show evidence
            if skill.mastery_evidence:
                print("Evidence:")
                for evidence in skill.mastery_evidence[-2:]:
                    print(f"  {evidence}")
    
    # Final summary
    final_summary = kg.get_learning_summary()
    print(f"\n🎉 Learning Session Complete!")
    print(f"   Competent Skills: {final_summary['skill_distribution']['competent']}")
    print(f"   Ready for Production: {'✅' if final_summary['ready_for_production'] else '❌'}")
    
    if final_summary['next_focus']:
        print(f"   Next Focus: {', '.join(final_summary['next_focus'][:2])}")
    
    # Save knowledge
    kg.save_knowledge(str(knowledge_file))
    print(f"\n💾 Knowledge saved to {knowledge_file}")
    
    # Provide next steps
    print(f"\n🚀 Next Steps:")
    if final_summary['ready_for_production']:
        print("   ✅ Ready to deploy Telegram bot!")
        print("   📝 Get bot token from @BotFather")
        print("   🚀 Deploy to Railway.app or Render.com")
    else:
        print("   🔄 Continue practicing skills in sandbox")
        print("   📚 Focus on: " + ", ".join(final_summary['next_focus'][:2]))
        print("   🧪 Run this script again after fixing issues")

if __name__ == "__main__":
    main()
