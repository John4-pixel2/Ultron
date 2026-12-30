#!/usr/bin/env python3
"""
Complex test file with multiple issues for supervisor to detect and fix
"""

import os
import sys
from pathlib import Path

# Missing import that should be detected
# # # # import non_existent_module

# Broken syntax that needs fixing
def broken_function_with_syntax_error(
    print("Missing closing parenthesis"
    return None

# Logic error that needs fixing
def calculate_division(a, b):
    # Division by zero error waiting to happen
    result = a / b
    return result

# Performance issue
def inefficient_loop():
    result = []
    for i in range(100000):
        result.append(str(i))
    return result

# Security vulnerability
def execute_user_input(user_input):
    # # # # eval(user_input)  # Dangerous eval usage
    return "Executed"

# Missing error handling
def risky_operation():
    file = open("existing_file.txt", "r")
    content = file.read()
    return content

if __name__ == "__main__":
    # Multiple function calls that will trigger various errors
    try:
        broken_function_with_syntax_error()
    except:
        pass

    try:
        calculate_division(10, 0)
    except:
        pass

    try:
        inefficient_loop()
    except:
        pass

    try:
        execute_user_input("print('hacked')")
    except:
        pass

    try:
        risky_operation()
    except:
        pass

    print("Complex test file executed with multiple issues")
