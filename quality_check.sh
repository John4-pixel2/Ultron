#!/bin/bash
# Qualitätsprüfung vor Commits

echo "🔍 Running quality checks..."

# Pylint mit Threshold
pylint_score=$(pylint . --score=y | grep "Your code has been rated" | grep -o '[0-9]\+\.[0-9]\+')
if (( $(echo "$pylint_score < 8.5" | bc -l) )); then
    echo "❌ Pylint score too low: $pylint_score"
    exit 1
fi

echo "✅ All quality checks passed!"
