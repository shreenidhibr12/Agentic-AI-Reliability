
from langchain_ollama import ChatOllama
import re


# ==========================================
# LLM CONFIGURATION
# ==========================================

llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)


# ==========================================
# CONTROLLED ERROR INJECTION
# ==========================================

# Keep False during normal experiments.
# Set True only for controlled retry experiments.

TEST_RETRY = False

error_injected = False


def reset_error_injection():
    global error_injected
    error_injected = False


# ==========================================
# CODE CLEANING
# ==========================================

def clean_generated_code(code):

    code = code.strip()

    # Remove Markdown code fences
    code = re.sub(r"^```(?:python)?\s*", "", code)
    code = re.sub(r"\s*```$", "", code)

    return code.strip()


# ==========================================
# CODE GENERATOR
# ==========================================

def generate_code(user_prompt, analysis, feedback=""):

    global error_injected

    print("\n========== CODE GENERATOR AGENT ==========")

    print("\nUser Request:", user_prompt)

    print("\nPrevious Feedback:")

    if feedback:
        print(feedback)
    else:
        print("No previous feedback.")

    # ======================================
    # CONTROLLED ERROR INJECTION
    # ======================================

    if TEST_RETRY and not error_injected:

        print("\n*** TEST MODE: INJECTING ONE CONTROLLED ERROR ***")

        error_injected = True

        return """
def solve(data):
    return 10 / 0
"""

    print("\nNo error injected.")
    print("Using LLM-generated code.")

    # ======================================
    # EXTRACT TASK INFORMATION
    # ======================================

    task_type = analysis.get("task_type", "")

    operation = analysis.get("operation")

    operands = analysis.get("operands", [])

    target = analysis.get("target")

    search_list = analysis.get("search_list", [])

    # ======================================
    # INPUT FORMAT INSTRUCTIONS
    # ======================================

    if task_type == "merge_sort":

        input_format = """
TASK TYPE: MERGE SORT

The input dictionary contains:

data["task_type"]
data["numbers"]

IMPORTANT:
- Read the list using data["numbers"].
- DO NOT use data["operands"].
- Implement actual recursive Merge Sort.
- Divide the list into two halves.
- Recursively sort both halves.
- Merge the sorted halves.
- Do not use sorted().
- Do not use list.sort().
- Handle empty lists and single-element lists.
- Return the sorted Python list.
"""

    elif task_type == "binary_search":

        input_format = """
TASK TYPE: BINARY SEARCH

The input dictionary contains:

data["task_type"]
data["search_list"]
data["target"]

IMPORTANT:
- Read the list using data["search_list"].
- Read the target using data["target"].
- Implement actual Binary Search.
- Use low, high and mid variables.
- Do not use linear search.
- Do not use .index().
- Do not use the in operator to search.
- Do not use bisect.
- Return a string in this format:

If found:
Element TARGET found at index INDEX.

If not found:
Element TARGET not found in the list.

Replace TARGET and INDEX with actual values.
Handle an empty list correctly.
"""

    elif task_type == "calculation":

        input_format = """
TASK TYPE: ARITHMETIC CALCULATION

The input dictionary contains:

data["task_type"]
data["operation"]
data["operands"]

IMPORTANT:
- Read the operation using data["operation"].
- Read the numbers using data["operands"].
- Perform the requested arithmetic operation.
- Support addition, subtraction, multiplication and division.
- Return the numerical result.
- Do not hardcode the expected answer.
"""

    else:

        input_format = """
TASK TYPE: GENERAL PYTHON PROGRAMMING

Use the information provided in the input dictionary.
Implement the requested task correctly.
Define a function named solve(data).
Return the result.
"""

    # ======================================
    # GENERATION PROMPT
    # ======================================

    prompt = f"""
You are a Python Code Generation Agent.

Your task is to generate correct executable Python code.

USER REQUEST:
{user_prompt}

ANALYZER INFORMATION:
{analysis}

TASK TYPE:
{task_type}

OPERATION:
{operation}

OPERANDS:
{operands}

TARGET:
{target}

SEARCH LIST:
{search_list}

INPUT FORMAT AND TASK REQUIREMENTS:
{input_format}

PREVIOUS VERIFICATION FEEDBACK:
{feedback if feedback else "No previous feedback."}

IMPORTANT RULES:

1. Define exactly one main function:

   def solve(data):

2. Use the input dictionary provided to the function.
3. Follow the exact input keys specified above.
4. Do not hardcode input values or expected answers.
5. Generate executable Python code only.
6. Do not include explanations.
7. Do not include Markdown code fences.
8. Do not use input() statements.
9. Correct errors mentioned in previous feedback.
10. Preserve the requested algorithm.
11. Return the result instead of printing it.
12. Do not use sorted() or .sort() for Merge Sort.
13. Do not use linear search for Binary Search.
14. Ensure all required return statements are present.

Generate the complete Python program now.
"""

    # ======================================
    # CALL LLM
    # ======================================

    try:

        response = llm.invoke(prompt)

        generated_code = response.content

        generated_code = clean_generated_code(generated_code)

        print("\nGenerated Code:")
        print(generated_code)

        return generated_code

    except Exception as e:

        print("\nCode Generation Error:", str(e))

        return """
def solve(data):
    raise RuntimeError("Code generation failed")
"""
