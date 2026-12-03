from executor import execute_code

code = """
a = 10
b = 20
print(a + b)
"""

result = execute_code(code)

print("\n--- EXECUTION RESULT ---")
print(result)