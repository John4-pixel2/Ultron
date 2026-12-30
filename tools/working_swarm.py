#!/usr/bin/env python3
"""
Working Code Healing Swarm - Minimal Version That Actually Works
"""
import ast
import os
import time
from pathlib import Path


def analyze_file(filepath):
    """Analyze a single file for issues"""
    issues = []
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        # Check for syntax errors
        try:
            ast.parse(content)
        except SyntaxError as e:
            issues.append({
                'type': 'syntax',
                'message': str(e),
                'severity': 'critical'
            })
        # Check for mixed indentation
        if '\t' in content and '    ' in content:
            issues.append({
                'type': 'indentation',
                'message': 'Mixed tabs and spaces',
                'severity': 'warning'
            })
        # Check for curly quotes (using character codes to avoid syntax errors)
        if any(q in content for q in [chr(8216), chr(8217), chr(8220), chr(8221)]):
            issues.append({
                'type': 'encoding',
                'message': 'Curly quotes detected',
                'severity': 'warning'
            })
        # Check for incomplete docstrings
        if content.count('"""') % 2 != 0:
            issues.append({
                'type': 'docstring',
                'message': 'Unclosed triple quotes',
                'severity': 'critical'
            })
    except Exception as e:
        issues.append({
            'type': 'read_error',
            'message': f'Cannot read file: {e}',
            'severity': 'critical'
        })
    return issues
def fix_file(filepath, issue_type):
    """Fix issues in a file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        original_content = content
        fixed = False
        if issue_type == 'encoding':
            # Fix curly quotes
            content = content.replace(chr(8216), "'")
            content = content.replace(chr(8217), "'")
            content = content.replace(chr(8220), '"')
            content = content.replace(chr(8221), '"')
            fixed = content != original_content
        elif issue_type == 'indentation':
            # Fix mixed indentation
            if '\t' in content:
                content = content.replace('\t', '    ')
                fixed = True
        elif issue_type == 'docstring':
            # Fix incomplete docstrings
            if content.count('"""') % 2 != 0:
                content += '\n"""'
                fixed = True
        if fixed:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
    except Exception as e:
        print(f"Error fixing {filepath}: {e}")
    return False
def main():
    """Main healing function"""
    print("🤖 Working Code Healing Swarm")
    print("=" * 50)
    project_root = Path('.')
    total_issues = 0
    fixed_issues = 0
    start_time = time.time()
    # Find all Python files
    python_files = []
    for filepath in project_root.rglob("*.py"):
        if any(skip in str(filepath) for skip in ['.venv', '__pycache__', 'site-packages']):
            continue
        python_files.append(filepath)
    print(f"📁 Scanning {len(python_files)} Python files...")
    # Analyze all files
    all_issues = []
    for filepath in python_files:
        issues = analyze_file(filepath)
        for issue in issues:
            issue['filepath'] = filepath
            all_issues.append(issue)
    total_issues = len(all_issues)
    print(f"📊 Found {total_issues} issues")
    # Group issues by type
    issues_by_type = {}
    for issue in all_issues:
        issue_type = issue['type']
        if issue_type not in issues_by_type:
            issues_by_type[issue_type] = []
        issues_by_type[issue_type].append(issue)
    # Fix issues by type
    for issue_type, issues in issues_by_type.items():
        print(f"🔧 Fixing {len(issues)} {issue_type} issues...")
        for issue in issues:
            filepath = issue['filepath']
            if fix_file(filepath, issue_type):
                fixed_issues += 1
    elapsed_time = time.time() - start_time
    # Results
    print("\n" + "=" * 50)
    print("🎯 HEALING RESULTS")
    print("=" * 50)
    print(f"📊 Total Issues: {total_issues}")
    print(f"✅ Fixed Issues: {fixed_issues}")
    print(f"❌ Failed Issues: {total_issues - fixed_issues}")
    print(f"⏱️  Time Taken: {elapsed_time:.2f} seconds")
    if total_issues > 0:
        success_rate = (fixed_issues / total_issues) * 100
        print(f"📈 Success Rate: {success_rate:.1f}%")
    print("\n🎉 Healing Complete!")
if __name__ == "__main__":
    main()
""""""

"""
