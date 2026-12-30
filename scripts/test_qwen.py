"""
Test script for Qwen API client via OpenRouter.

This script allows you to test the Qwen API client with different prompts and parameters.
"""
import argparse
import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv

project_root = Path(__file__).parent.parent
if str(project_root) not in sys.path:
    sys.path.insert(0, str(project_root))
from src.ai_swarm_supervisor.providers.qwen_client import QwenClient


def parse_arguments():
    """Parse command line arguments."""
    parser = argparse.ArgumentParser(description='Test Qwen API client via OpenRouter')
    parser.add_argument('prompt', nargs='?', default='Hello, how are you?', help='The prompt to send to the Qwen API')
    parser.add_argument('--system-prompt', default='You are a helpful assistant.', help='System prompt to set the behavior of the assistant')
    parser.add_argument('--max-tokens', type=int, default=100, help='Maximum number of tokens to generate')
    parser.add_argument('--temperature', type=float, default=0.7, help='Sampling temperature (0.1 to 1.0)')
    parser.add_argument('--model', default='qwen/qwen2-72b-instruct', help='Model to use (default: qwen/qwen2-72b-instruct)')
    parser.add_argument('--api-key', help='Qwen API key (overrides BANK_QWEN_API_KEY env var)')
    parser.add_argument('--json', action='store_true', help='Output the full JSON response')
    return parser.parse_args()

def main():
    """Main function to test Qwen API client via OpenRouter."""
    args = parse_arguments()
    load_dotenv()
    api_key = args.api_key or os.getenv('BANK_QWEN_API_KEY')
    if not api_key or api_key == 'your_qwen_api_key_here':
        print('❌ Error: Qwen API key not found.')
        print('Please set the BANK_QWEN_API_KEY environment variable or use --api-key')
        return 1
    try:
        print(f'🚀 Initializing Qwen client with model: {args.model}')
        client = QwenClient(api_key=api_key, model=args.model)
        print(f'📤 Sending prompt: {args.prompt}')
        print(f'   System: {args.system_prompt}')
        print(f'   max_tokens: {args.max_tokens}, temperature: {args.temperature}')
        response = client.generate_text(prompt=args.prompt, system_prompt=args.system_prompt, max_tokens=args.max_tokens, temperature=args.temperature)
        print('\n📥 Response:')
        print('-' * 50)
        if args.json:
            print(json.dumps(response, indent=2, ensure_ascii=False))
        else:
            try:
                content = response['choices'][0]['message']['content']
                print(content)
            except (KeyError, IndexError) as e:
                print('Could not extract content from response. Use --json to see full response.')
                print(json.dumps(response, indent=2, ensure_ascii=False))
        print('-' * 50)
        if 'usage' in response:
            print('\n📊 Usage:')
            usage = response['usage']
            print(f'  Prompt tokens: {usage.get('prompt_tokens', 'N/A')}')
            print(f'  Completion tokens: {usage.get('completion_tokens', 'N/A')}')
            print(f'  Total tokens: {usage.get('total_tokens', 'N/A')}')
        return 0
    except Exception as e:
        print(f'\n❌ Error: {str(e)}')
        if hasattr(e, 'response') and e.response is not None:
            try:
                print(f'Response: {e.response.json()}')
            except:
                print(f'Response text: {e.response.text}')
        return 1
if __name__ == '__main__':
    sys.exit(main())
