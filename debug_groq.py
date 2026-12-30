import logging
import os

from dotenv import load_dotenv

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)
load_dotenv()
print('\n=== Environment Variables ===')
print(f'GROQ_API_KEY: {('*' * 8 + os.getenv('GROQ_API_KEY', '')[-4:] if os.getenv('GROQ_API_KEY') else 'Not set')}')
print(f'ENV: {os.getenv('ENV', 'development')}')
try:
    print('\n=== Testing Groq Client ===')
    from groq import Groq
    api_key = os.getenv('GROQ_API_KEY')
    if not api_key:
        print('❌ GROQ_API_KEY not found in environment variables')
    else:
        print('✅ Found GROQ_API_KEY in environment')
        try:
            client = Groq(api_key=api_key)
            print('✅ Successfully created Groq client')
            print('\n=== Testing Groq API ===')
            completion = client.chat.completions.create(model='llama-3.3-70b-versatile', messages=[{'role': 'system', 'content': 'You are a helpful assistant.'}, {'role': 'user', 'content': 'Say hello in German.'}], max_tokens=20)
            print(f'✅ API Response: {completion.choices[0].message.content}')
        except Exception as e:
            print(f'❌ Failed to initialize Groq client: {str(e)}')
except ImportError:
    print('❌ Groq package not installed. Please install it with: pip install groq')
except Exception as e:
    print(f'❌ Unexpected error: {str(e)}')
