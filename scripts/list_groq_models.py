#!/usr/bin/env python3
"""
List available Groq models
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
PROJECT_ROOT = Path(__file__).parent.parent
load_dotenv(PROJECT_ROOT / '.env')

from groq import Groq

client = Groq(api_key=os.getenv("GROQ_API_KEY"))
models = client.models.list()

print("Available Groq Models:")
print("=" * 60)
for m in models.data:
    print(f"{m.id}")
