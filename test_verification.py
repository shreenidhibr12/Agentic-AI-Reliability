from analyzer_agent import analyze_prompt
from code_generator_agent import generate_code
from executor import execute_code
from verification_agent import verify_output

prompt = "Generate a Python program to find the sum of two numbers."

# Agent 1: Analyze
analysis = analyze_prompt(prompt)

# Agent 2: Generate code
code = generate_code(prompt, analysis)

# Executor: Execute code
execution_result = execute_code("""
a = 10
b = 20
print(a + b)
""")

# Agent 3: Verify
verification = verify_output(
    prompt,
    analysis,
    code,
    execution_result
)

print("\n--- VERIFICATION RESULT ---")
print(verification)