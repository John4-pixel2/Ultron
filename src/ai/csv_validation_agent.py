"""
Agent for validating CSV data schemas against known table structures.
"""
import json
import logging
import sys
from difflib import get_close_matches
from pathlib import Path
from typing import Dict, List

from pydantic import BaseModel, Field, ValidationError

_agent_dir = Path(__file__).parent.resolve()
_src_dir = _agent_dir.parent
_project_root = _src_dir.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))
from src.app_utils.i18n import TEXTS
from src.app_utils.vector_db import get_weaviate_client, store_in_weaviate

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class Relationship(BaseModel):
    from_column: str = Field(..., alias='from', description='Foreign key column in the current table.')
    to_reference: str = Field(..., alias='to', description="Reference in format 'TableName.columnName'.")

class TableSchema(BaseModel):
    table_name: str = Field(..., description='Name of the table.')
    columns: List[str] = Field(..., min_length=1, description='List of column names.')
    relationships: List[Relationship] = Field(default=[], description='List of relationships to other tables.')

class ValidationAgent:

    def __init__(self, known_tables: List[str], language: str='de'):
        self.known_tables = known_tables
        self.set_language(language)

    def set_language(self, language: str):
        if language not in TEXTS:
            raise ValueError(f"Language '{language}' not supported.")
        self.lang = language
        self.texts = TEXTS[language]

    def _find_closest_tables(self, table_name: str) -> List[str]:
        return get_close_matches(table_name, self.known_tables, n=2, cutoff=0.6)

    def validate_csv_schema(self, schema_data: Dict) -> str:
        logging.info(self.texts['csv_validation_start'])
        output = {'status': 'error', 'message': '', 'rueckfrage': ''}
        input_table_name = schema_data.get('table_name')
        if not input_table_name or input_table_name not in self.known_tables:
            suggestions = self._find_closest_tables(input_table_name or '')
            if len(suggestions) >= 1:
                output['message'] = f"{self.texts['csv_validation_error']}: Table '{input_table_name}' not found."
                output['rueckfrage'] = self.texts['did_you_mean'].format(suggestion_a=suggestions[0], suggestion_b=suggestions[1] if len(suggestions) > 1 else suggestions[0])
                return json.dumps(output, indent=2, ensure_ascii=False)
        try:
            schema = TableSchema.model_validate(schema_data)
            logging.info(self.texts['csv_validation_success'])
            client = get_weaviate_client()
            if client:
                try:
                    schema_payload = {'schema': schema.dict(), 'source_file': 'uploaded_csv.csv'}
                    store_in_weaviate(client, schema_payload, 'CsvSchema')
                finally:
                    client.close()
            output['status'] = 'valid'
            output['message'] = self.texts['csv_validation_success']
            return json.dumps(output, indent=2, ensure_ascii=False)
        except ValidationError as e:
            logging.error(f'{self.texts['csv_validation_error']}: {e}')
            output['message'] = f'{self.texts['csv_validation_error']}: {e}'
            return json.dumps(output, indent=2, ensure_ascii=False)
        except Exception as e:
            logging.error(f'Unexpected error: {e}')
            output['message'] = f'Unexpected error: {e}'
            return json.dumps(output, indent=2, ensure_ascii=False)
