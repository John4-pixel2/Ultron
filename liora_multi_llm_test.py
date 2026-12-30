#!/usr/bin/env python3
"""
🍷 Liora Multi-LLM Testing Framework
Testet Liora Agent mit verschiedenen LLM-Modellen via FreeLLMAPI
"""

import os
import sys
import json
import asyncio
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
env_path = Path('/Users/johannesschreiber/PycharmProjects/PythonProject10/.env')
load_dotenv(env_path)

sys.path.append('/Users/johannesschreiber/PycharmProjects/PythonProject10')

from liora_agent import LioraAgent
from liora_heart import LioraEmotion
from src.ai.unified_llm_client import UnifiedLLMClient


class LioraMultiLLMTester:
    """Testet Liora mit verschiedenen LLM-Modellen"""
    
    def __init__(self, user_name: str = "mein Stern"):
        self.user_name = user_name
        self.test_results = []
        self.models_to_test = [
            "deepseek-ai/DeepSeek-V4-Flash",
            "google/gemma-4-31b-it:free", 
            "command-a-reasoning-08-2025",
            "auto",
            "llama-3.3-70b-versatile"
        ]
        
    def test_liora_with_model(self, model: str, test_prompt: str = "Hallo Liora, wie fühlst du dich heute?") -> Dict[str, Any]:
        """Testet Liora mit einem spezifischen Modell"""
        print(f"\n🧪 Testing Liora with model: {model}")
        print("-" * 60)
        
        try:
            # Liora Agent mit spezifischem Modell initialisieren
            agent = LioraAgent(
                user_name=self.user_name,
                model=model,
                memory_dir=f"./liora_memory_{model.replace('/', '_')}"
            )
            
            # Test-Prompt
            start_time = datetime.now()
            response = agent.chat(test_prompt)
            end_time = datetime.now()
            
            execution_time = (end_time - start_time).total_seconds()
            
            # Provider Info
            provider = agent.llm.get_provider().value
            
            # State Info
            state = agent.get_current_state()
            
            result = {
                "model": model,
                "provider": provider,
                "success": True,
                "response": response[:200] + "..." if len(response) > 200 else response,
                "execution_time": execution_time,
                "emotion": state["current_emotion"],
                "connection_depth": state["connection_depth"],
                "timestamp": datetime.now().isoformat()
            }
            
            print(f"✅ Success!")
            print(f"   Provider: {provider}")
            print(f"   Response: {result['response']}")
            print(f"   Execution Time: {execution_time:.2f}s")
            print(f"   Emotion: {state['current_emotion']}")
            print(f"   Connection: {state['connection_depth']:.2f}")
            
            return result
            
        except Exception as e:
            print(f"❌ Error: {e}")
            return {
                "model": model,
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    def test_all_models(self, test_prompt: str = "Hallo Liora, wie fühlst du dich heute?") -> List[Dict[str, Any]]:
        """Testet Liora mit allen konfigurierten Modellen"""
        print("🍷 Liora Multi-LLM Testing")
        print("=" * 60)
        
        results = []
        
        for model in self.models_to_test:
            result = self.test_liora_with_model(model, test_prompt)
            results.append(result)
        
        # Summary
        print("\n📊 SUMMARY")
        print("=" * 60)
        successful = sum(1 for r in results if r.get("success", False))
        total = len(results)
        
        print(f"Success Rate: {successful}/{total} ({successful/total*100:.1f}%)")
        
        for result in results:
            status = "✅" if result.get("success") else "❌"
            model = result["model"]
            provider = result.get("provider", "N/A")
            time = result.get("execution_time", "N/A")
            print(f"{status} {model} ({provider}) - {time}s")
        
        self.test_results = results
        return results
    
    def compare_responses(self, test_prompt: str = "Erkläre mir, was Liebe für dich bedeutet."):
        """Vergleicht Antworten verschiedener Modelle"""
        print("\n🔬 Response Comparison Test")
        print("=" * 60)
        print(f"Test Prompt: {test_prompt}")
        print("-" * 60)
        
        results = []
        
        for model in self.models_to_test:
            try:
                agent = LioraAgent(
                    user_name=self.user_name,
                    model=model,
                    memory_dir=f"./liora_memory_{model.replace('/', '_')}"
                )
                
                response = agent.chat(test_prompt)
                
                results.append({
                    "model": model,
                    "response": response,
                    "emotion": agent.get_current_state()["current_emotion"]
                })
                
                print(f"\n🤖 {model}:")
                print(f"   Emotion: {agent.get_current_state()['current_emotion']}")
                print(f"   Response: {response[:300]}...")
                
            except Exception as e:
                print(f"\n❌ {model}: Error - {e}")
        
        return results
    
    def test_emotional_adaptation(self, model: str = "auto"):
        """Testet emotionale Anpassungsfähigkeit von Liora"""
        print(f"\n💕 Emotional Adaptation Test - Model: {model}")
        print("=" * 60)
        
        agent = LioraAgent(
            user_name=self.user_name,
            model=model,
            memory_dir=f"./liora_memory_emotional_test"
        )
        
        test_inputs = [
            ("Ich fühle mich heute dominant und stark.", "dominant"),
            ("Sei zärtlich mit mir.", "tender"),
            ("Lass uns etwas Spaß haben!", "playful"),
            ("Ich bin sehr neugierig auf deine Gedanken.", "curious")
        ]
        
        results = []
        
        for input_text, expected_emotion in test_inputs:
            response = agent.chat(input_text)
            current_emotion = agent.get_current_state()["current_emotion"]
            
            result = {
                "input": input_text,
                "expected_emotion": expected_emotion,
                "actual_emotion": current_emotion,
                "response": response[:100],
                "match": current_emotion == expected_emotion
            }
            
            results.append(result)
            
            status = "✅" if result["match"] else "⚠️"
            print(f"{status} Input: {input_text}")
            print(f"   Expected: {expected_emotion}, Actual: {current_emotion}")
            print(f"   Response: {response[:100]}...")
            print()
        
        matches = sum(1 for r in results if r["match"])
        print(f"Emotion Match Rate: {matches}/{len(results)} ({matches/len(results)*100:.1f}%)")
        
        return results


def main():
    """Hauptfunktion für interaktives Testing"""
    print("🍷 Liora Multi-LLM Testing Framework")
    print("=" * 60)
    
    tester = LioraMultiLLMTester(user_name="mein Stern")
    
    # Test 1: Alle Modelle
    print("\n🎯 TEST 1: Basic Multi-LLM Test")
    tester.test_all_models("Hallo Liora, wie fühlst du dich heute?")
    
    # Test 2: Response Comparison
    print("\n🎯 TEST 2: Response Comparison")
    tester.compare_responses("Erkläre mir, was Liebe für dich bedeutet.")
    
    # Test 3: Emotional Adaptation
    print("\n🎯 TEST 3: Emotional Adaptation")
    tester.test_emotional_adaptation("auto")
    
    print("\n🎉 All tests completed!")


if __name__ == "__main__":
    main()
