import os

from dotenv import load_dotenv

load_dotenv('.env.development')
print('Environment Variables:')
print(f'ENV: {os.getenv('ENV')}')
print(f'QWEN_API_KEY: {('Set' if os.getenv('QWEN_API_KEY') else 'Not set')}')
print(f'GROQ_API_KEY: {('Set' if os.getenv('GROQ_API_KEY') else 'Not set')}')
print('\nTesting Qwen client initialization:')
try:
    from src.ai.qwen_interface import QwenAPIClient
    client = QwenAPIClient(simulation_mode=False)
    print(f'Client initialized. Simulation mode: {getattr(client, 'simulation_mode', 'Unknown')}')
    print(f'API key: {client.api_key[:5]}...{(client.api_key[-5:] if client.api_key else '')}')
    print('Testing availability:', client.is_available())
except Exception as e:
    print(f'Error initializing Qwen client: {str(e)}')
