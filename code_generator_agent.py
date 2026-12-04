
import ast
import re
from langchain_ollama import ChatOllama


# ==========================================
# CONFIGURATION
# ==========================================

MODEL_NAME = "llama3.2:3b"

llm = ChatOllama(
    model=MODEL_NAME,
    temperature=0
)

# Set True only when performing controlled error-injection experiments.
TEST_RETRY = False

error_injected = False


def reset_error_injection():
    """
    Reset the controlled error-injection flag.
    Call this before starting a new experiment.
    """
    global error_injected
    error_injected = False


# ==========================================
# REMOVE MARKDOWN CODE FENCES
# ==========================================

def clean_generated_code(code):

    code = code.strip()

    code = re.sub(
        r"^```python\s*",
        "",
        code,
        flags=re.IGNORECASE
    )

    code = re.sub(
        r"^```\s*",
        "",
        code
    )

    code = re.sub(
        r"\s*```$",
        "",
        code
    )

    return code.strip()


# ==========================================
# AST HELPER FUNCTIONS
# ==========================================

def get_solve_function(tree):

    for node in tree.body:

        if isinstance(node, ast.FunctionDef) and node.name == "solve":
            return node

    return None


def get_function(tree, function_name):

    for node in tree.body:

        if isinstance(node, ast.FunctionDef):
            if node.name == function_name:
                return node

    return None


def contains_function_call(node, function_name):

    for child in ast.walk(node):

        if isinstance(child, ast.Call):

            if isinstance(child.func, ast.Name):
                if child.func.id == function_name:
                    return True

    return False


# ==========================================
# CODE VALIDATION
# ==========================================

def validate_generated_code(code, task_type):

    try:

        tree = ast.parse(code)

    except SyntaxError as error:

        return False, f"Syntax error: {error}"

    solve_function = get_solve_function(tree)

    if solve_function is None:

        return False, "Generated code must contain a solve(data) function."

    # --------------------------------------
    # MERGE SORT VALIDATION
    # --------------------------------------

    if task_type == "merge_sort":

        merge_sort_function = get_function(
            tree,
            "merge_sort"
        )

        merge_function = get_function(
            tree,
            "merge"
        )

        if merge_sort_function is None:

            return False, "Merge sort function is missing."

        if merge_function is None:

            return False, "Merge function is missing."

        # Prevent using built-in sorting.
        for node in ast.walk(tree):

            if isinstance(node, ast.Call):

                if isinstance(node.func, ast.Name):

                    if node.func.id == "sorted":
                        return False, "Do not use sorted(). Implement merge sort."

                if isinstance(node.func, ast.Attribute):

                    if node.func.attr == "sort":
                        return False, "Do not use .sort(). Implement merge sort."

        # Require recursive calls.
        recursive_calls = 0

        for node in ast.walk(merge_sort_function):

            if isinstance(node, ast.Call):

                if isinstance(node.func, ast.Name):

                    if node.func.id == "merge_sort":
                        recursive_calls += 1

        if recursive_calls < 2:

            return False, "Merge sort must recursively sort both halves."

        # Require slicing for dividing the list.
        has_left_slice = False
        has_right_slice = False

        for node in ast.walk(merge_sort_function):

            if isinstance(node, ast.Subscript):

                if isinstance(node.value, ast.Name):
                    if node.value.id == "numbers":

                        if isinstance(node.slice, ast.Slice):

                            if node.slice.upper is not None:
                                has_left_slice = True

                            if node.slice.lower is not None:
                                has_right_slice = True

        if not has_left_slice or not has_right_slice:

            return False, "Merge sort must divide the list using left and right slices."

        if not contains_function_call(solve_function, "merge_sort"):

            return False, "solve(data) must call merge_sort()."

    # --------------------------------------
    # BINARY SEARCH VALIDATION
    # --------------------------------------

    elif task_type == "binary_search":

        source = ast.unparse(tree).lower()

        # Require binary search variables.
        required_variables = ["low", "high", "mid"]

        for variable in required_variables:

            if not re.search(r"\b" + variable + r"\b", source):

                return False, f"Binary search must use the variable {variable}."

        # Require a loop.
        has_while_loop = any(
            isinstance(node, ast.While)
            for node in ast.walk(solve_function)
        )

        if not has_while_loop:

            return False, "Binary search must use a while loop."

        # Require comparison and midpoint calculation.
        has_mid_calculation = False
        has_target_comparison = False

        for node in ast.walk(solve_function):

            if isinstance(node, ast.Assign):

                for target in node.targets:

                    if isinstance(target, ast.Name):
                        if target.id == "mid":

                            has_mid_calculation = True

            if isinstance(node, ast.Compare):

                if isinstance(node.left, ast.Subscript):

                    if isinstance(node.left.value, ast.Name):
                        if node.left.value.id == "search_list":

                            has_target_comparison = True

        if not has_mid_calculation:

            return False, "Binary search must calculate the middle index."

        if not has_target_comparison:

            return False, "Binary search must compare the middle element with the target."

        # Require a return after the while loop.
        # This handles the case where the target is not found.
        loop_index = None

        for index, node in enumerate(solve_function.body):

            if isinstance(node, ast.While):
                loop_index = index
                break

        if loop_index is None:

            return False, "Binary search while loop is missing."

        statements_after_loop = solve_function.body[loop_index + 1:]

        has_final_return = any(
            isinstance(node, ast.Return)
            for node in statements_after_loop
        )

        if not has_final_return:

            return False, (
                "Missing final return after the binary search loop. "
                "Return a not-found message when the target is absent."
            )

        # Require a not-found message in the code.
        if "not found" not in source:

            return False, "Binary search must return a not-found message."

        # Require a found message.
        if "found at index" not in source:

            return False, "Binary search must return the found element's index."

    # --------------------------------------
    # GENERAL VALIDATION
    # --------------------------------------

    return True, "Code validation passed."


# ==========================================
# CONTROLLED ERROR INJECTION
# ==========================================

def create_error_code():

    return '''
def solve(data):
    return 10 / 0
'''


# ==========================================
# TASK-SPECIFIC PROMPTS
# ==========================================

def get_task_instructions(task_type):

    # --------------------------------------
    # MERGE SORT
    # --------------------------------------

    if task_type == "merge_sort":

        return """
TASK: Implement MERGE SORT.

Requirements:

1. Define a function named merge_sort(numbers).
2. Define a function named merge(left, right).
3. Use recursion to divide the list into two halves.
4. Use numbers[:mid] for the left half.
5. Use numbers[mid:] for the right half.
6. Merge the two sorted halves.
7. Define solve(data).
8. Inside solve(data), read data["numbers"].
9. Return the sorted list.
10. Do not use sorted().
11. Do not use list.sort().
12. Do not use another sorting algorithm.
13. Do not use input().
14. Do not print the result.
15. Handle empty lists and single-element lists.

Use this implementation structure:

def merge_sort(numbers):
    if len(numbers) <= 1:
        return numbers

    mid = len(numbers) // 2

    left_half = merge_sort(numbers[:mid])
    right_half = merge_sort(numbers[mid:])

    return merge(left_half, right_half)


def merge(left, right):
    merged = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):

        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])

    return merged


def solve(data):
    numbers = data["numbers"]
    return merge_sort(numbers)

Generate a complete implementation.
"""

    # --------------------------------------
    # BINARY SEARCH
    # --------------------------------------

    elif task_type == "binary_search":

        return """
TASK: Implement BINARY SEARCH.

Requirements:

1. Define solve(data).
2. Read data["search_list"].
3. Read data["target"].
4. Implement actual binary search.
5. Use low, high and mid variables.
6. Use a while low <= high loop.
7. Calculate mid = (low + high) // 2.
8. Compare search_list[mid] with target.
9. Update low or high correctly.
10. If the target is found, return:
    f"Element {target} found at index {mid}."
11. IMPORTANT: If the loop finishes without finding the target,
    you MUST return:
    f"Element {target} not found in the list."
12. The not-found return MUST be outside and after the while loop.
13. Do not use linear search.
14. Do not use list.index().
15. Do not use input().
16. Do not print the result.

Use this exact structure:

def solve(data):

    search_list = data["search_list"]
    target = data["target"]

    low = 0
    high = len(search_list) - 1

    while low <= high:

        mid = (low + high) // 2

        if search_list[mid] == target:
            return f"Element {target} found at index {mid}."

        elif search_list[mid] < target:
            low = mid + 1

        else:
            high = mid - 1

    return f"Element {target} not found in the list."

IMPORTANT:
The final return after the while loop is compulsory.
Without it, the function returns None when the target is absent.

Generate a complete implementation.
"""

    # --------------------------------------
    # ADDITION
    # --------------------------------------

    elif task_type == "calculation":

        return """
TASK: Implement the requested arithmetic operation.

Requirements:

1. Define solve(data).
2. Read data["operation"].
3. Read data["operands"].
4. Support add, subtract, multiply and divide.
5. Return the calculated result.
6. Do not use input().
7. Do not print the result.
8. Handle division by zero safely.
"""

    return """
Generate a Python solution using a function named solve(data).
Use the input dictionary provided.
Do not use input().
Return the result instead of printing it.
"""


# ==========================================
# MAIN CODE GENERATOR
# ==========================================

def generate_code(user_prompt, analysis, feedback=""):

    global error_injected

    print("\n========== CODE GENERATOR AGENT ==========")

    task_type = analysis.get("task_type", "general")

    # --------------------------------------
    # CONTROLLED ERROR INJECTION
    # --------------------------------------

    if TEST_RETRY and not error_injected:

        print("\nControlled error injection enabled.")
        print("Injecting division-by-zero error.")

        error_injected = True

        return create_error_code()

    # --------------------------------------
    # PREPARE PROMPT
    # --------------------------------------

    task_instructions = get_task_instructions(task_type)

    prompt = f"""
You are a Python code generation component in an Agentic AI reliability system.

Your task is to generate correct, executable Python code.

USER REQUEST:
{user_prompt}

ANALYZER OUTPUT:
{analysis}

TASK TYPE:
{task_type}

TASK-SPECIFIC REQUIREMENTS:
{task_instructions}

PREVIOUS VERIFICATION FEEDBACK:
{feedback if feedback else "No previous feedback."}

IMPORTANT GENERAL RULES:

1. Generate complete Python code.
2. Define the required solve(data) function.
3. Use the input dictionary provided by the workflow.
4. Do not use input().
5. Do not print the final answer.
6. Return the result from solve(data).
7. Do not include explanations.
8. Do not include Markdown code fences.
9. Correct every issue mentioned in previous verification feedback.
10. Carefully check all edge cases before generating the code.

Return ONLY Python source code.
"""

    # --------------------------------------
    # GENERATE CODE
    # --------------------------------------

    try:

        response = llm.invoke(prompt)

        generated_code = clean_generated_code(
            response.content
        )

        print("\nGenerated Code:")
        print(generated_code)

    except Exception as error:

        print("\nCode generation error:", error)

        return f'''
def solve(data):
    raise RuntimeError("Code generation failed: {str(error)}")
'''

    # --------------------------------------
    # VALIDATE GENERATED CODE
    # --------------------------------------

    is_valid, validation_message = validate_generated_code(
        generated_code,
        task_type
    )

    print("\nCode Validation:", validation_message)

    if is_valid:

        print("\nGenerated code accepted.")

        return generated_code

    # --------------------------------------
    # REJECT INVALID CODE
    # --------------------------------------

    print("\nGenerated code rejected.")
    print("Validation feedback:", validation_message)

    # Return a runtime error so the workflow's
    # executor and retry mechanism can detect it.

    safe_message = validation_message.replace('"', "'")

    return f'''
def solve(data):
    raise RuntimeError("{safe_message}")
'''
