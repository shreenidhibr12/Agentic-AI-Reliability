
import re
from langchain_ollama import ChatOllama

# ==========================================
# INITIALIZE LLM
# ==========================================

llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)


# ==========================================
# HELPER FUNCTION: CONVERT NUMBERS
# ==========================================

def convert_number(value):

    return float(value) if "." in value else int(value)


# ==========================================
# ANALYZER AGENT
# ==========================================

def analyze_prompt(user_prompt):

    prompt = user_prompt.lower().strip()

    print("\n========== ANALYZER DEBUG ==========")
    print("UPDATED ANALYZER CODE IS RUNNING")
    print("User Prompt:", user_prompt)

    # ======================================
    # STEP 1: EXTRACT NUMBERS
    # ======================================

    numbers = re.findall(r'-?\d+(?:\.\d+)?', prompt)

    operands = [convert_number(n) for n in numbers]

    operation = None
    expected_output = None
    error = None

    target = None
    search_list = None
    task_type = "general"

    # ======================================
    # STEP 2: IDENTIFY BINARY SEARCH
    # ======================================

    if "binary search" in prompt:

        task_type = "binary_search"

        # Format 1:
        # Binary search for 25 in the sorted list [...]
        #
        # Format 2:
        # Perform binary search to find 25 in the sorted list [...]
        #
        # Format 3:
        # Use binary search to find 25 in the list [...]

        match = re.search(
            r'binary\s+search\s+'
            r'(?:(?:to\s+)?find|for)\s+'
            r'(-?\d+(?:\.\d+)?)\s+'
            r'in\s+(?:the\s+)?(?:sorted\s+)?list\s+(.+)',
            prompt
        )

        # Format 4:
        # Find 25 using binary search in the sorted list [...]

        if not match:

            match = re.search(
                r'find\s+(-?\d+(?:\.\d+)?)\s+'
                r'(?:using|with)\s+binary\s+search\s+'
                r'in\s+(?:the\s+)?(?:sorted\s+)?list\s+(.+)',
                prompt
            )

        if match:

            # Extract target
            target = convert_number(match.group(1))

            # Extract list elements
            list_numbers = re.findall(
                r'-?\d+(?:\.\d+)?',
                match.group(2)
            )

            search_list = [
                convert_number(n)
                for n in list_numbers
            ]

            # Retain operands for compatibility
            operands = [target] + search_list

            # Validate search list
            if not search_list:

                error = "Search list is empty."

            elif search_list != sorted(search_list):

                error = "Binary search requires a sorted list."

        else:

            error = (
                "Could not identify the target and search list. "
                "Example: Binary search for 20 in the sorted "
                "list 10, 15, 20, 25, 30."
            )

    # ======================================
    # STEP 3: IDENTIFY MERGE SORT
    # ======================================

    elif "merge sort" in prompt:

        task_type = "merge_sort"

    # ======================================
    # STEP 4: IDENTIFY MATHEMATICAL TASKS
    # ======================================

    else:

        if any(word in prompt for word in [
            "add", "sum", "addition", "plus"
        ]):

            operation = "add"

        elif "subtract" in prompt:

            operation = "subtract"

            # Handle: Subtract 15 from 50
            if "from" in prompt and len(operands) >= 2:

                operands = [operands[1], operands[0]]

        elif "minus" in prompt:

            operation = "subtract"

        elif any(word in prompt for word in [
            "multiply", "multiplication", "times"
        ]):

            operation = "multiply"

        elif any(word in prompt for word in [
            "divide", "division"
        ]):

            operation = "divide"

        if operation is not None:

            task_type = "calculation"

    # ======================================
    # STEP 5: CALCULATE EXPECTED RESULT
    # ======================================

    if operation is not None and len(operands) < 2:

        error = "Two operands are required."

    elif operation is not None:

        a = operands[0]
        b = operands[1]

        if operation == "add":

            expected_output = a + b

        elif operation == "subtract":

            expected_output = a - b

        elif operation == "multiply":

            expected_output = a * b

        elif operation == "divide":

            if b == 0:

                error = "Division by zero is undefined."

            else:

                expected_output = a / b

    # ======================================
    # STEP 6: DEBUG STRUCTURED INFORMATION
    # ======================================

    print("TASK TYPE:", task_type)
    print("OPERATION:", operation)
    print("OPERANDS:", operands)
    print("TARGET:", target)
    print("SEARCH LIST:", search_list)
    print("EXPECTED OUTPUT:", expected_output)
    print("ERROR:", error)

    # ======================================
    # STEP 7: ASK LLM TO ANALYZE REQUEST
    # ======================================

    instruction = f"""
    You are an Analyzer Agent.

    Analyze the user's request.

    Identify:
    1. Task type
    2. Programming language
    3. Main operation
    4. Required inputs
    5. Requirements and constraints

    Do not generate code.
    Do not calculate the expected result.

    User request:
    {user_prompt}
    """

    response = llm.invoke(instruction)

    # ======================================
    # STEP 8: RETURN STRUCTURED INFORMATION
    # ======================================

    return {
        "task_type": task_type,
        "operation": operation,
        "operands": operands,
        "target": target,
        "search_list": search_list,
        "expected_output": expected_output,
        "error": error,
        "llm_analysis": response.content
    }
