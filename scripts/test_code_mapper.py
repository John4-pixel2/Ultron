"""
Test script for the enhanced CodeMapper functionality.
"""
import logging
import sys
from pathlib import Path
from pprint import pprint

project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))
from src.ai.code_mapper import CodeMapper
from src.app_utils.vector_db import db_manager

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')

def test_code_mapper():
    """Test the CodeMapper with a sample project."""
    print('🚀 Starting Code Mapper Test')
    mapper = CodeMapper(project_root=project_root, max_workers=4)
    try:
        print('\n🔍 Generating code map...')
        file_maps = mapper.generate_code_map()
        print(f'\n✅ Code mapping completed!')
        print(f'   - Processed: {len(mapper.processed_files)} files')
        print(f'   - Skipped: {len(mapper.skipped_files)} files')
        print(f'   - Errors: {len(mapper.error_files)}')
        if mapper.error_files:
            print('\n❌ Files with errors:')
            for path, error in list(mapper.error_files.items())[:5]:
                print(f'   - {path.relative_to(project_root)}: {error}')
            if len(mapper.error_files) > 5:
                print(f'   - ... and {len(mapper.error_files) - 5} more')
        print('\n🔎 Sample data from Weaviate:')
        try:
            client = db_manager.client
            if client and client.is_connected():
                collection = client.collections.get('CodeMap')
                results = collection.query.fetch_objects(limit=3)
                for obj in results.objects:
                    props = obj.properties
                    print(f'\n📄 File: {props.get('file_path')}')
                    print(f'   - Classes: {len(props.get('classes', []))}')
                    print(f'   - Functions: {len(props.get('functions', []))}')
                    print(f'   - Imports: {len(props.get('imports', []))}')
        except Exception as e:
            print(f'⚠️  Error querying Weaviate: {str(e)}')
        return 0
    except Exception as e:
        print(f'❌ Test failed: {str(e)}', file=sys.stderr)
        return 1
    finally:
        if db_manager.client and db_manager.client.is_connected():
            db_manager.close()
if __name__ == '__main__':
    sys.exit(test_code_mapper())
