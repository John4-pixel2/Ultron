"""
Robust Demo Orchestrator

This script provides a stable, non-LLM-based demonstration of the core
agent workflow: data extraction, transformation, and persistence. It uses
Pydantic for data validation and is aligned with the latest agent interfaces.
"""
import os
import sys
from pathlib import Path
from typing import Any, Dict, List

from pydantic import BaseModel, Field

DEMO_ROOT = Path(__file__).parent
PROJECT_ROOT = DEMO_ROOT.parent.parent.parent.resolve()
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))
from src.config.config_loader import load_secrets_into_environment

load_secrets_into_environment()
from src.ai.database_agent import DatabaseAgent
from src.ai.retrieval_agent import RetrievalAgent


class ProductRecord(BaseModel):
    """Defines the exact data structure for a product to be inserted into the DB."""
    id: int
    title: str
    description: str
    price: float
    brand: str

def run_demo_flow():
    """Executes the entire demo workflow step-by-step."""
    print('--- 🚀 Starting Demo Orchestration ---')
    print('\n[0/3] Performing pre-flight checks...')
    retrieval_agent = RetrievalAgent()
    db_agent = DatabaseAgent()
    db_available = db_agent.is_available()
    if not db_available:
        print('⚠️  Warning: DatabaseAgent is disabled. Persistence step will be skipped.')
    else:
        print('✅ All agents and dependencies are available.')
    print('\n[1/3] Assigning task to RetrievalAgent...')
    products_data = retrieval_agent.fetch_and_summarize('https://dummyjson.com/products')
    if not products_data or not products_data.get('products'):
        print('🔴 Demo HALTED: No data was extracted. Cannot proceed to database insertion.')
        return
    print(f'✅ RetrievalAgent successfully extracted {len(products_data['products'])} product records.')
    print('\n[2/3] Validating and transforming data using Pydantic...')
    valid_products: List[Dict[str, Any]] = []
    products_list = products_data.get('products', [])
    for p_data in products_list[:5]:
        try:
            product_record = ProductRecord(**p_data)
            valid_products.append(product_record.model_dump())
        except Exception as e:
            print(f'⚠️  Skipping invalid product record (ID: {p_data.get('id')}): {e}')
    print(f'✅ {len(valid_products)} records passed validation.')
    print('\n[3/3] Assigning task to DatabaseAgent...')
    if not db_available:
        print('🟡 SKIPPED: Database persistence was skipped because the agent is disabled.')
        print('\n--- ✅ Demo Orchestration Finished (Partial Success) ---')
    else:
        insertion_result = db_agent.insert_data('products', valid_products)
        print(f'Database Agent Report: {insertion_result.get('message', 'No response.')}')
        print('\n--- ✅ Demo Orchestration Finished (Full Success) ---')
if __name__ == '__main__':
    run_demo_flow()
