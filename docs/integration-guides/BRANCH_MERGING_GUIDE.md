# 🔄 Branch Integration Guide

## 📋 Overview

This guide provides standardized procedures for merging between branches in the AI Testing Framework project.

---

## 🌳 Branch Structure

```
main                    # Production-ready code
├── dev/ai-refactoring  # AI-driven refactoring work
└── ai-testing-experiment # AI/ML experimentation
```

### Branch Purposes
- **main**: Stable production code
- **dev/ai-refactoring**: Development work for AI code improvements
- **ai-testing-experiment**: Experimental AI testing and validation

---

## 🎯 Integration Scenarios

### Scenario 1: ai-testing-experiment → dev/ai-refactoring

#### When to Use
- Schema optimizations are complete and tested
- AI testing framework is validated
- Ready for integration with refactoring work

#### Step-by-Step Process

##### 1. Pre-Merge Validation
```bash
# Ensure source branch is clean
git checkout ai-testing-experiment
git status

# Run all tests
source .venv/bin/activate
python -m pytest tests/
python execute_sql_schema.py all

# Record validation results
python scripts/track_validation_results.py --record-schema-validation

# Generate final report
python scripts/track_validation_results.py --export pre_merge_report.json
```

##### 2. Create Integration Branch
```bash
# Create integration branch from target
git checkout dev/ai-refactoring
git pull origin dev/ai-refactoring
git checkout -b integrate/ai-optimizations

# Merge source branch
git merge --no-ff ai-testing-experiment -m "feat: Integrate AI testing optimizations

- Schema optimization framework
- AI testing validation system
- Performance monitoring capabilities
- Comprehensive documentation

Validation results: See pre_merge_report.json"
```

##### 3. Conflict Resolution
```bash
# Check for conflicts
git status

# Common conflict patterns:
# 1. SQL file conflicts - Use production schema
# 2. Python import conflicts - Resolve manually
# 3. Documentation conflicts - Merge both versions

# Resolve conflicts systematically
git mergetool  # Use visual merge tool

# Test after resolution
python execute_sql_schema.py validate
```

##### 4. Integration Testing
```bash
# Run comprehensive integration tests
python -m pytest tests/integration/

# Test merged functionality
python execute_sql_schema.py all

# Performance validation
python scripts/performance_validation.py

# Record integration results
python scripts/track_validation_results.py --record-integration-test
```

##### 5. Complete Integration
```bash
# Add and commit resolved merge
git add .
git commit -m "resolve: Merge conflicts and integration testing

- All conflicts resolved
- Integration tests passing
- Performance validation complete
- Ready for development continuation"

# Push to remote
git push origin integrate/ai-optimizations

# Create pull request to dev/ai-refactoring
```

---

### Scenario 2: dev/ai-refactoring → main

#### When to Use
- AI refactoring work is complete
- All tests are passing
- Production readiness checklist complete
- Documentation is updated

#### Step-by-Step Process

##### 1. Production Readiness Checklist
```bash
# Run production readiness script
python scripts/production_readiness_check.py

# Verify all items:
# ✅ All tests passing
# ✅ Security audit complete
# ✅ Performance benchmarks met
# ✅ Documentation updated
# ✅ Rollback plan ready
```

##### 2. Create Release Branch
```bash
# Create release branch from main
git checkout main
git pull origin main
git checkout -b release/v1.1.0

# Merge development branch
git merge --no-ff dev/ai-refactoring -m "release: Prepare v1.1.0

Features:
- AI testing framework integration
- Schema optimization system
- Performance monitoring
- Enhanced security policies

Changes:
- 12 performance indexes added
- 8 RLS policies enhanced
- AI validation system implemented
- Comprehensive documentation"
```

##### 3. Final Testing
```bash
# Complete test suite
python -m pytest tests/ --cov=src --cov-report=html

# Performance benchmarking
python scripts/benchmark_production.py

# Security validation
python scripts/security_audit.py

# Documentation validation
python scripts/validate_docs.py
```

##### 4. Production Deployment
```bash
# Tag release
git tag -a v1.1.0 -m "Production release v1.1.0

AI Testing Framework Features:
- Schema optimization with 12 indexes
- AI-driven validation system
- Performance monitoring
- Enhanced security with RLS
- Comprehensive documentation

Performance Improvements:
- Query latency: -50%
- RLS overhead: -30%
- Security coverage: 100%
- Test coverage: 95%"

# Merge to main
git checkout main
git merge --no-ff release/v1.1.0 -m "release: Merge v1.1.0 to main"

# Push to production
git push origin main --tags
```

---

## 🚨 Conflict Resolution Patterns

### 1. Schema File Conflicts

#### Pattern: Index Creation Conflicts
```sql
-- Conflict: Different index definitions
-- Resolution: Use performance-optimized version

-- Choose the version with:
-- 1. Better performance characteristics
-- 2. CONCURRENTLY creation
-- 3. IF NOT EXISTS safety
```

#### Pattern: RLS Policy Conflicts
```sql
-- Conflict: Different RLS policy definitions
-- Resolution: Use more restrictive version

-- Prioritize:
-- 1. Security over convenience
-- 2. Admin claim support
-- 3. Comprehensive coverage
```

### 2. Python Code Conflicts

#### Pattern: Import Statement Conflicts
```python
# Conflict: Different import ordering
# Resolution: Use isort to standardize

# Run:
isort src/ tests/
black src/ tests/
```

#### Pattern: Function Signature Conflicts
```python
# Conflict: Different function parameters
# Resolution: Use more comprehensive signature

# Merge parameters, maintain backward compatibility
def function_name(param1, param2, new_param=None):
    """Merged function with backward compatibility"""
```

### 3. Documentation Conflicts

#### Pattern: Version-Specific Information
```markdown
# Conflict: Different version numbers
# Resolution: Use branch-specific documentation

# Keep separate docs:
docs/ai-testing-experiment/README.md
docs/dev/ai-refactoring/README.md
docs/main/README.md
```

---

## 🔄 Automated Integration Tools

### 1. Pre-Merge Validation Script
```python
# scripts/pre_merge_validation.py
import subprocess
import sys
from validation_tracker import ValidationTracker

def run_pre_merge_validation():
    """Run comprehensive pre-merge validation"""
    tracker = ValidationTracker()

    # 1. Test suite
    test_result = subprocess.run([
        'python', '-m', 'pytest', 'tests/', '--cov=src'
    ], capture_output=True)

    if test_result.returncode != 0:
        print("❌ Tests failed")
        sys.exit(1)

    # 2. Schema validation
    schema_result = subprocess.run([
        'python', 'execute_sql_schema.py', 'validate'
    ], capture_output=True)

    # 3. Record results
    tracker.record_results("pre_merge_validation", {
        "tests_passed": test_result.returncode == 0,
        "schema_valid": schema_result.returncode == 0,
        "timestamp": datetime.now().isoformat()
    })

    print("✅ Pre-merge validation complete")

if __name__ == "__main__":
    run_pre_merge_validation()
```

### 2. Conflict Detection Script
```python
# scripts/conflict_detector.py
import subprocess
import json

def detect_potential_conflicts(branch1, branch2):
    """Detect potential merge conflicts before merging"""

    # Get file differences
    diff_result = subprocess.run([
        'git', 'diff', '--name-only', f'{branch1}...{branch2}'
    ], capture_output=True, text=True)

    changed_files = diff_result.stdout.strip().split('\n')

    # Analyze conflict potential
    conflicts = {
        "high_risk": [],
        "medium_risk": [],
        "low_risk": []
    }

    for file_path in changed_files:
        if file_path.endswith('.sql'):
            conflicts["high_risk"].append(file_path)
        elif file_path.endswith('.py'):
            conflicts["medium_risk"].append(file_path)
        elif file_path.endswith('.md'):
            conflicts["low_risk"].append(file_path)

    return conflicts
```

---

## 📊 Integration Metrics

### Success Metrics
- **Merge Success Rate**: Target >95%
- **Integration Time**: Target <2 hours
- **Conflict Resolution**: Target <30 minutes
- **Test Pass Rate**: Target 100%

### Quality Gates
- All tests must pass
- No critical security issues
- Performance benchmarks met
- Documentation complete

---

## 🚨 Emergency Procedures

### Rollback Plan
```bash
# If merge causes issues, rollback immediately
git checkout main
git revert -m 1 <merge_commit_hash>
git push origin main

# Tag rollback
git tag -a v1.1.0-rollback -m "Emergency rollback v1.1.0"
git push origin v1.1.0-rollback
```

### Hotfix Process
```bash
# Create hotfix branch
git checkout -b hotfix/critical-issue main

# Fix issue
# ... make changes ...

# Test and merge
git checkout main
git merge --no-ff hotfix/critical-issue
git tag -a v1.1.1 -m "Hotfix v1.1.1"
```

---

## 📚 Reference Materials

### Git Commands Cheat Sheet
```bash
# Branch operations
git branch -a                    # List all branches
git checkout <branch>            # Switch branch
git checkout -b <new>            # Create new branch
git merge <branch>               # Merge branch
git merge --no-ff <branch>       # Merge without fast-forward

# Conflict resolution
git status                       # Check conflicts
git mergetool                    # Visual merge tool
git add .                        # Mark conflicts resolved
git commit                        # Complete merge

# Tagging
git tag -a v1.0.0 -m "Message"   # Create annotated tag
git push origin --tags            # Push all tags
```

### Validation Commands
```bash
# Run all validations
python scripts/pre_merge_validation.py

# Check for conflicts
python scripts/conflict_detector.py ai-testing-experiment dev/ai-refactoring

# Generate integration report
python scripts/track_validation_results.py --report --branch dev/ai-refactoring
```

---

*This guide ensures consistent, reliable branch integration across the AI Testing Framework project.*
