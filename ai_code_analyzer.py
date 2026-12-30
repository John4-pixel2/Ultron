"""
AI Code Analyzer

This script analyzes the codebase structure and generates a summary
that can be provided to AI assistants before they make changes.
"""
import ast
import json
import os
import sys
from typing import Any, Dict, List, Optional


def scan_directory(directory: str, ignore_dirs: List[str]=None) -> Dict[str, Any]:
    """Scan a directory and generate a summary of its structure

    Args:
        directory: Directory to scan
        ignore_dirs: Directories to ignore

    Returns:
        Summary of directory structure
    """
    if ignore_dirs is None:
        ignore_dirs = ['.git', '__pycache__', '.idea', 'venv', '.venv']
    result = {'files': [], 'modules': [], 'directories': []}
    try:
        for item in os.listdir(directory):
            full_path = os.path.join(directory, item)
            if os.path.isdir(full_path) and item in ignore_dirs:
                continue
            if os.path.isdir(full_path):
                subdir_summary = scan_directory(full_path, ignore_dirs)
                result['directories'].append({'name': item, 'path': full_path, 'content': subdir_summary})
            elif item.endswith('.py'):
                module_info = analyze_python_file(full_path)
                result['files'].append(item)
                if module_info:
                    result['modules'].append(module_info)
            else:
                result['files'].append(item)
    except Exception as e:
        print(f'Error scanning directory {directory}: {e}')
    return result

def analyze_python_file(file_path: str) -> Optional[Dict[str, Any]]:
    """Analyze a Python file and extract information about its contents

    Args:
        file_path: Path to the Python file

    Returns:
        Information about the Python file
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            source_code = f.read()
        tree = ast.parse(source_code, filename=file_path)
        docstring = ast.get_docstring(tree)
        imports = []
        functions = []
        classes = []
        for node in ast.walk(tree):
            if isinstance(node, (ast.Import, ast.ImportFrom)):
                imports.append(ast.unparse(node))
            elif isinstance(node, ast.FunctionDef):
                functions.append(node.name)
            elif isinstance(node, ast.ClassDef):
                classes.append(node.name)
        return {'file': os.path.basename(file_path), 'path': file_path, 'docstring': docstring, 'imports': imports, 'functions': functions, 'classes': classes}
    except Exception as e:
        print(f'Error analyzing file {file_path}: {e}')
        return None

def generate_summary(structure: Dict[str, Any], max_depth: int=3) -> str:
    """Generate a human-readable summary of the codebase structure

    Args:
        structure: Structure information from scan_directory
        max_depth: Maximum depth to include in the summary

    Returns:
        Human-readable summary
    """
    summary = ['# Codebase Structure Summary\n']

    def process_directory(dir_info, depth=0):
        if depth > max_depth:
            return
        indent = '  ' * depth
        dir_name = os.path.basename(dir_info['path'])
        summary.append(f'{indent}- Directory: **{dir_name}**\n')
        if dir_info['content']['modules']:
            summary.append(f'{indent}  Modules:\n')
            for module in dir_info['content']['modules']:
                summary.append(f'{indent}  - `{module['file']}`: {(module['docstring'][:100] + '...' if module['docstring'] and len(module['docstring']) > 100 else module['docstring'] or 'No docstring')}\n')
                if module['functions']:
                    summary.append(f'{indent}    Functions: {', '.join([f'`{f}`' for f in module['functions']])}\n')
                if module['classes']:
                    summary.append(f'{indent}    Classes: {', '.join([f'`{c}`' for c in module['classes']])}\n')
        for subdir in dir_info['content']['directories']:
            process_directory(subdir, depth + 1)
    root_info = {'path': os.getcwd(), 'content': structure}
    process_directory(root_info)
    return '\n'.join(summary)

def main():
    """Main function"""
    print('Analyzing codebase structure...')
    structure = scan_directory('.')
    summary = generate_summary(structure)
    with open('codebase_summary.md', 'w') as f:
        f.write(summary)
    print(f'Summary saved to codebase_summary.md')
    print("\nHere's a preview of the summary:")
    print('=' * 80)
    print(summary[:500] + '...' if len(summary) > 500 else summary)
    print('=' * 80)
    print('\nProvide this summary to AI assistants before asking for code changes.')
if __name__ == '__main__':
    main()
