"""Check API key for hidden characters."""
import os

api_key = os.environ.get('QWEN_API_KEY', '')
print(f'Key length: {len(api_key)} characters')
print(f'Key as hex: {api_key.encode('utf-8').hex()}')
print(f'Key as list of chars: {list(api_key)}')
