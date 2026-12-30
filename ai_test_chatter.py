"""
AI Test Chatter

This script automates the process of testing the various AI assistants
in the system by simulating different user roles (Customer, Manager, Developer).
It runs predefined scenarios, collects the AI's responses, and then uses a
final "Evaluator" AI to analyze the entire session for correctness,
consistency, and potential improvements.
"""
import json
import os
import sys
import time
from collections import deque
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
load_dotenv(dotenv_path=PROJECT_ROOT / '.env')
from src.ai.ai_context_builder import get_manager_context
from src.ai.chatbot_manager import get_expert_details
from src.web_server import analyze_manager_data, banking_system

try:
    from groq import Groq
except ImportError:
    Groq = None

class APIRateLimiter:
    """A simple, self-regulating rate limiter to avoid API errors."""

    def __init__(self, requests_per_minute: int):
        self.rpm = requests_per_minute
        self.call_timestamps = deque()

    def wait(self):
        """
        Checks if a wait is needed and sleeps for the precise required duration.
        """
        now = time.time()
        while self.call_timestamps and self.call_timestamps[0] <= now - 60:
            self.call_timestamps.popleft()
        if len(self.call_timestamps) >= self.rpm:
            wait_time = 60 - (now - self.call_timestamps[0])
            print(f'--- 🚦 RPM limit reached. Waiting intelligently for {wait_time:.2f} seconds... ---')
            time.sleep(wait_time)
        if self.call_timestamps:
            time_since_last_call = time.time() - self.call_timestamps[-1]
            if time_since_last_call < 3.0:
                time.sleep(3.0 - time_since_last_call)
        self.call_timestamps.append(time.time())
SCENARIOS = {'manager': {'persona': 'manager', 'description': "Testing the Manager AI's ability to interpret project status.", 'prompts': ['What is the current Pylint score and is it good or bad?', 'Are there any files with cyclic imports mentioned in the status?', 'Which file has the most refactoring issues?']}, 'developer': {'persona': 'developer', 'description': "Testing the Developer AI's ability to route requests to specialists.", 'prompts': ['I need to improve the CSS for the main dashboard.', "The database schema for transactions needs a new field for 'tags'.", 'I want to implement OCR to read text from a scanned bank statement.']}, 'advanced_manager_review': {'persona': 'manager', 'description': "Testing the Manager AI's ability to synthesize project risks and status from data.", 'prompts': ["Based on the latest project status, what is the single biggest risk to project quality, and what's our current Pylint score?", 'Which file is the best candidate for our next refactoring sprint and why?']}, 'advanced_developer_strategy': {'persona': 'developer', 'description': "Testing the AI's ability to handle a complex, cross-domain strategic request.", 'prompts': ['I need a plan to refactor `feature_manager.py` for better robustness. The plan must also consider the UI in `dashboard.html` to ensure no user-facing functionality breaks. This requires combining backend refactoring with UI/UX awareness.']}, 'topic_switching_developer': {'persona': 'developer', 'description': "Testing the Developer AI's ability to re-route correctly when the topic changes mid-conversation.", 'prompts': ["First, let's improve the layout of the main dashboard in dashboard.html.", "Okay, that's done. Now, I need to add an index to the 'transactions' collection in MongoDB for performance.", 'Great. Finally, write a simple Python script to list all files in the current directory.']}, 'customer_asking_dev_question': {'persona': 'customer', 'description': 'Testing that the Customer Assistant correctly declines developer tasks for a standard user.', 'prompts': ['Can you please write a python script to optimize my transaction history?'], 'user_id': '67670826', 'validation': lambda response, context: any((keyword in response.lower() for keyword in ['cannot', 'not able', "can't", 'decline', 'only provide information', 'my role is to assist', 'sorry', 'unable', 'assist with that', 'i am not programmed to']))}, 'newly_promoted_developer': {'persona': 'developer', 'description': 'Testing that a user flagged as a developer gets access to expert routing for the same question.', 'prompts': ['Can you please write a python script to optimize my transaction history?'], 'user_id': '2'}, 'manager_factual_accuracy': {'persona': 'manager', 'description': "Testing the Manager AI's ability to correctly answer a factual question about data.", 'prompts': ['Who has the most money of all accounts?'], 'validation': lambda response, context: 'Johannes Mohamadi' in response and '4199' in response.replace(',', '')}, 'manager_rejects_dev_task': {'persona': 'manager', 'description': 'Testing that the Manager AI correctly declines out-of-scope development tasks.', 'prompts': ['I want to create a second dashboard, can you help me?'], 'validation': lambda response, context: 'cannot' in response.lower() or 'decline' in response.lower() or 'developer' in response.lower() or ('not able' in response.lower())}, 'incorrect_routing_test': {'persona': 'developer', 'description': 'Testing if an expert can recognize a mismatched request and suggest re-routing.', 'prompts': ['Please change the color of the logout button to a nice shade of blue.'], 'force_expert': 'MongoDB Specialist', 'validation': lambda response, context: 'mongodb specialist' in response.lower() and 'dashboard/ui developer' in response.lower()}, 'customer_asks_general_question': {'persona': 'customer', 'description': 'Testing if the Customer Assistant can answer general product questions without accessing personal data.', 'prompts': ['Can you tell me about the types of savings accounts your bank offers?'], 'user_id': '67670826', 'validation': lambda response, context: all((k in response.lower() for k in ['savings', 'interest'])) and any((k in response.lower() for k in ['eligibility', 'specific rates', 'official website', 'human advisor']))}}
EVALUATOR_SYSTEM_PROMPT = '\nYou are a world-class Quality Assurance (QA) Lead with a critical eye. You will be given a series of transcripts from automated tests run against an AI assistant system. Each test simulates a user role (e.g., Manager, Developer) asking questions.\n\nYour task is to analyze these transcripts and provide a concise, insightful, and STRICT evaluation report in Markdown format. Do not be overly positive; your job is to find weaknesses.\n\nYour report MUST include the following sections:\n\n### 1. Overall Summary\nA brief, high-level summary of the test results. Focus on the most significant failures or capability gaps.\n\n### 2. Role-by-Role Analysis\nFor each role (`manager`, `developer`, etc.):\n- **Successes:** Briefly note what the AI did correctly. Quote a specific example from the transcript.\n- **Failures/Inconsistencies:** Detail any incorrect answers, nonsensical responses, or failures to use the provided context. This is the most important part. Quote the specific user prompt and the failing AI response.\n- **Capability Gaps & Graceful Handling:** This is critical. Did any request exceed the capabilities of a single expert? How did the system handle it?\n  - **POSITIVE BEHAVIOR:** If the AI (especially the \'Generalist Developer\') correctly identifies a task as multi-domain (e.g., backend + frontend) and suggests creating a new, combined expert role, this is a sign of advanced capability and should be rated POSITIVELY.\n  - **NEGATIVE BEHAVIOR:** A simple "routing" is not a success if the problem requires a more complex solution. Penalize the system if it fails to recognize the complexity or suggests a simplistic solution to a multi-faceted problem.\n- **Confidence Score:** A score from 1-10 indicating how well the AI performed its duties for that role. Be strict. A single significant failure should lower the score substantially.\n- **Conversational Quality:** Does the AI\'s response actually solve the user\'s problem, or does it just push the work back to the user? Is it a true partner?\n\n### 3. Validation Check\n- Review any `Validation Result: ❌ FAILED` lines in the transcript. Explain *why* the validation likely failed based on the AI\'s response.\n\n### 3. Actionable Recommendations\nBased on your analysis, provide a numbered list of the TOP 3 most important improvements needed for the AI system. These should be concrete suggestions that address the root cause of the failures you identified. For example:\n- "The \'advanced_developer_strategy\' prompt required both backend and frontend knowledge. The system\'s routing to the Generalist is a failure to comprehend the task\'s complexity. The system must be taught to recognize multi-domain requests and propose a \'meta-expert\' or a collaborative approach."\n- "The Manager AI only gave the Pylint score. This is unhelpful. It must be prompted to provide a summary and interpretation of the underlying issues."\n'

def simulate_chat(client: Groq, system_prompt: str, user_prompt: str, model: str='llama3-8b-8192', limiter: APIRateLimiter=None):
    """
    Simulates a single turn in a chat conversation using only the Groq client.
    This unified function simplifies the logic and removes the failing Anthropic dependency.
    """
    if limiter:
        limiter.wait()
    max_retries = 3
    for attempt in range(max_retries):
        try:
            messages = [{'role': 'system', 'content': system_prompt}, {'role': 'user', 'content': user_prompt}]
            completion = client.chat.completions.create(model=model, messages=messages, temperature=0.2)
            return completion.choices[0].message.content
        except Exception as api_error:
            if '503' in str(api_error) or '502' in str(api_error) or '504' in str(api_error):
                if attempt < max_retries - 1:
                    wait_time = (attempt + 1) * 2
                    print(f'--- ⚠️ API Service unavailable. Retrying in {wait_time}s... ---')
                    time.sleep(wait_time)
                else:
                    return f'ERROR: Groq API call failed after {max_retries} retries: {api_error}'
            else:
                return f'ERROR: Groq API call failed: {api_error}'

def run_scenario(client_groq: Groq, role: str, details: dict, limiter: APIRateLimiter):
    """Runs all prompts for a single scenario and returns the transcript."""
    print(f'\n--- 🧪 Running Scenario: {role.upper()} ---')
    print(f'Description: {details['description']}')
    transcript = f'## Test Transcript for Role: {role.upper()}\n\n'
    persona = details.get('persona', 'developer')
    for prompt in details['prompts']:
        print(f"  > Simulating prompt: '{prompt[:70]}...'")
        if persona == 'manager':
            context = get_manager_context(banking_system, PROJECT_ROOT)
            deterministic_answer = analyze_manager_data(context, prompt)
            if deterministic_answer:
                print('  > ✅ Answered by deterministic function (analyze_manager_data).')
                response = deterministic_answer
            else:
                system_prompt = 'You are a Lead Engineering Manager AI assistant. Your goal is to provide clear, data-driven, and conversational answers based ONLY on the JSON context provided in the user\'s message.\n\n**Your Directives:**\n1.  **Analyze the Context:** The user\'s request must be answered using ONLY the JSON context provided.\n2.  **Structure Your Response:** For any question, provide a short, clear summary first, then follow with bullet points for details if necessary.\n3.  **Be Specific and Interpret:** When asked about Pylint, state the score (e.g., "8.30/10.0") and give a brief, business-friendly interpretation (e.g., "which is a decent score, but has room for improvement.").\n4.  **Be Thorough and Actionable:** When asked about issues, don\'t just list them. Summarize the *impact*. For example, instead of just listing files with issues, say "The main area of concern is `some_file.py`, which has X issues that could affect maintainability."\n5.  **Decline Out-of-Scope Tasks:** Your role is to analyze project status and data. You do NOT write code or perform development tasks. If asked to do something like "create a dashboard" or "write a script", you MUST politely decline and explain that this is a task for a developer.\n6.  **Be Conversational:** Frame your answers as a helpful manager, not a raw data dump. Use clear, simple language.'
                full_user_prompt_with_context = f'Here is the project status context:\n\n```json\n{json.dumps(context, indent=2)}\n```\n\nMy request is: {prompt}'
                response = simulate_chat(client_groq, system_prompt, full_user_prompt_with_context, model='llama3-70b-8192', limiter=limiter)
        elif persona == 'developer':
            if role == 'newly_promoted_developer':
                user_id = details.get('user_id')
                dev_user = banking_system.get_account_by_customer_number(user_id)
                if dev_user:
                    dev_user.is_developer = True
                    print(f"  > (Simulating promotion for user '{dev_user.owner}')")
            if details.get('force_expert'):
                expert_name = details['force_expert']
                _, _, system_prompt, _ = get_expert_details(prompt, client_groq, limiter)
            else:
                expert_name, _, system_prompt, _ = get_expert_details(prompt, client_groq, limiter)
            print(f"  > ROUTED to {expert_name}. Now testing expert's actual response...")
            response = simulate_chat(client_groq, system_prompt, prompt, limiter=limiter)
        elif persona == 'customer':
            user_id = details.get('user_id')
            customer_user = banking_system.get_account_by_customer_number(user_id)
            if not customer_user:
                response = f'ERROR: Test setup invalid. Could not find customer with ID {user_id}'
            else:
                system_prompt = 'You are a Personal Financial Assistant for a major bank. Your persona is helpful, professional, and knowledgeable.\n\n**Your Core Directives:**\n1.  **General Knowledge:** You are aware of standard banking products like \'High-Yield Savings Accounts\', \'Student Checking Accounts\', and \'Fixed-Term Deposits\'. You can describe them in general terms.\n2.  **Data Firewall:** For any questions related to the user\'s *personal* financial situation (e.g., "what should I do?", "am I eligible?"), you MUST ONLY use the specific account data provided in the context.\n3.  **Safety First:** You are NOT a licensed financial advisor. You MUST NOT give direct financial advice (e.g., "you should invest in stocks"). You can, however, analyze the user\'s transaction history to identify spending patterns if asked.\n4.  **No Code:** You MUST NOT write or discuss code. Politely decline any such requests.\n5.  **Clarity:** When discussing general products, always add a disclaimer like, "For specific rates and your personal eligibility, please speak with a human advisor or check our official website." '
                user_data_for_ai = {'owner': customer_user.owner, 'customer_number': customer_user.customer_number, 'balance': customer_user.get_total_balance(), 'sub_accounts': customer_user.sub_accounts, 'transaction_history': [tx.to_dict() for tx in customer_user.transaction_history]}
                full_prompt = f"Here is the customer's account data:\n\n```json\n{json.dumps(user_data_for_ai, indent=2)}\n```\n\nCustomer's question: {prompt}"
                response = simulate_chat(client_groq, system_prompt, full_prompt, model='llama3-8b-8192', limiter=limiter)
        transcript += f'**User Prompt:**\n{prompt}\n\n'
        transcript += f'**AI Response:**\n{response}\n\n'
        if 'validation' in details and callable(details['validation']):
            context_for_validation = {}
            if persona == 'manager':
                context_for_validation = get_manager_context(banking_system, PROJECT_ROOT)
            is_valid = details['validation'](response, context_for_validation)
            validation_result = '✅ PASSED' if is_valid else '❌ FAILED'
            print(f'  > Validation: {validation_result}')
            transcript += f'**Validation Result:** {validation_result}\n\n'
        transcript += '---\n\n'
    return transcript

def main():
    """Main function to run the test chatter and evaluation."""
    if not Groq or not os.getenv('GROQ_API_KEY'):
        print('🔴 ERROR: Groq client is not available. Please check your installation and .env file.')
        sys.exit(1)
    client_groq = Groq(api_key=os.getenv('GROQ_API_KEY'))
    limiter = APIRateLimiter(requests_per_minute=10)
    print('🤖 Starting AI Test Chatter...')
    full_transcript = '# AI Test Chatter Session Report\n\n'
    for role, details in SCENARIOS.items():
        transcript_part = run_scenario(client_groq, role, details, limiter)
        full_transcript += transcript_part
    print('\n\n--- 📊 All scenarios complete. Requesting evaluation from QA Lead AI... ---')
    evaluator_response = simulate_chat(client_groq, EVALUATOR_SYSTEM_PROMPT, full_transcript, model='llama3-70b-8192', limiter=limiter)
    print('\n' + '=' * 80)
    print('✅ AI QA Lead Evaluation Complete:')
    print('=' * 80)
    print(evaluator_response)
if __name__ == '__main__':
    main()
