"""
Evaluator Agent Tool

This script acts as a meta-cognitive agent. It analyzes mission logs and
success tracker data to provide strategic feedback on the performance of the
entire AI agent swarm, enabling the system to learn and self-improve.
"""
import json
import os
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from dotenv import load_dotenv

load_dotenv()
from src.ai.agent_factory import AgentFactory
from src.ai.qwen_interface import QwenAPIClient


def run_evaluation():
    """
    Orchestrates the evaluation process.
    """
    print('--- 🧠 Starting Evaluator Agent for Meta-Analysis ---')
    log_dir = PROJECT_ROOT / 'logs' / 'missions'
    try:
        mission_logs = sorted(log_dir.glob('mission_*.json'), key=os.path.getmtime, reverse=True)[:5]
        if not mission_logs:
            print('No mission logs found to analyze.')
            return
    except FileNotFoundError:
        print('Logs directory not found. No analysis can be performed.')
        return
    summary = 'Analysis of the last missions:\n\n'
    for log_path in mission_logs:
        with open(log_path, 'r', encoding='utf-8') as f:
            log_data = json.load(f)
            summary += f"- Mission '{log_data['objective']}' ended with status: {log_data['final_status']}\n"
            if log_data.get('plan'):
                summary += f'  - Plan had {len(log_data['plan'])} steps.\n'
    try:
        qwen_api_key = os.getenv('QWEN_API_KEY')
        evaluator_client = None
        if qwen_api_key:
            print('--- Attempting to use Qwen client for evaluation... ---')
            qwen_client = QwenAPIClient(api_key=qwen_api_key)
            is_qwen_ready, reason = qwen_client.is_available()
            if is_qwen_ready:
                evaluator_client = qwen_client
                print('--- ✅ Qwen client is available. Using for meta-analysis. ---')
        if not evaluator_client:
            print('--- ⚠️  Qwen client not available. Falling back to default Groq client. ---')
            factory = AgentFactory()
            agents = factory.create_agents()
            if not agents or 'triage' not in agents:
                raise RuntimeError('Could not create a suitable AI agent for evaluation.')
            evaluator_client = agents['triage'].clients[0]
    except Exception as e:
        print(f'🔴 Failed to initialize Evaluator Agent: {e}')
        return
    system_prompt = "You are an expert AI System Analyst. Your task is to review a summary of recent agent missions and provide one concrete, actionable suggestion to improve the framework's performance or robustness. Focus on recurring failures or inefficiencies."
    user_prompt = f'Based on the following mission summary, what is the single most important improvement we should make to our agent framework?\n\n{summary}'
    print('\n--- Asking Evaluator AI for strategic feedback... ---')
    response = evaluator_client.get_text_response(system_prompt, user_prompt)
    if response.get('success'):
        print("\n--- 💡 Evaluator's Suggestion for Self-Improvement ---")
        print(response.get('raw_response'))
    else:
        print('\n--- ❌ Evaluator AI failed to provide feedback. ---')
        print(f'   Details: {response.get('details')}')
if __name__ == '__main__':
    run_evaluation()
