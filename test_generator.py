from analyzer_agent import analyze_prompt
from code_generator_agent import generate_code

prompt = "Generate a Python program to find the sum of two numbers."

# Step 1: Analyze the prompt
analysis = analyze_prompt(prompt)

print("\n--- ANALYZER OUTPUT ---")
print(analysis)

# Step 2: Generate code
code = generate_code(prompt, analysis)

print("\n--- GENERATED CODE ---")
print(code)