
from langchain_ollama import ChatOllama
import re
import ast

# ==========================================
# INITIALIZE LLM
# ==========================================

llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)


# ==========================================
# HELPER: EXTRACT LIST FROM OUTPUT
# ==========================================

def extract_list(output):

    try:
        match = re.search(r'\[[^\]]*\]', output)

        if match:
            return ast.literal_eval(match.group())

    except (ValueError, SyntaxError):
        pass

    return None


# ==========================================
# HELPER: VERIFY BINARY SEARCH
# ==========================================

def verify_binary_search(analysis, output):

    print("\n--- BINARY SEARCH VERIFICATION ---")

    # Get structured inputs from Analyzer
    target = analysis.get("target")
    search_list = analysis.get("search_list")

    print("Target:", target)
    print("Search List:", search_list)
    print("Execution Output:", output)

    if target is None or search_list is None:

        return {
            "passed": False,
            "reason": "Target or search list is missing.",
            "feedback": "Check the Analyzer Agent's structured output."
        }

    # Independently calculate expected index
    expected_index = (
        search_list.index(target)
        if target in search_list
        else -1
    )

    print("Expected Index:", expected_index)

    # Case 1: Element not found
    if re.search(r'\bnot found\b', output, re.IGNORECASE):

        print("NOT FOUND CONDITION DETECTED")

        actual_index = -1

    # Case 2: Element found
    else:

        index_match = re.search(
            r'\bindex\s+(-?\d+)\s*\.?$',
            output,
            re.IGNORECASE
        )

        if index_match is None:

            return {
                "passed": False,
                "reason": "Could not identify the returned search index.",
                "feedback": "Print the binary search result with its index."
            }

        actual_index = int(index_match.group(1))

    print("Actual Index:", actual_index)

    # Compare expected and actual results
    if actual_index == expected_index:

        print("BINARY SEARCH VERIFICATION PASSED")

        return {
            "passed": True,
            "reason": (
                f"Expected index {expected_index}, "
                f"actual index {actual_index}."
            ),
            "feedback": ""
        }

    print("BINARY SEARCH VERIFICATION FAILED")

    return {
        "passed": False,
        "reason": (
            f"Expected index {expected_index}, "
            f"but received index {actual_index}."
        ),
        "feedback": (
            f"Correct the binary search implementation. "
            f"Expected index: {expected_index}."
        )
    }


# ==========================================
# HELPER: VERIFY MERGE SORT
# ==========================================

def verify_merge_sort(analysis, output):

    print("\n--- MERGE SORT VERIFICATION ---")

    operands = analysis.get("operands", [])

    if not operands:

        return {
            "passed": False,
            "reason": "Input list is missing.",
            "feedback": "Check the Analyzer Agent's extracted numbers."
        }

    # Independently sort input values
    expected = sorted(operands)

    # Extract actual sorted list
    actual = extract_list(output)

    print("Expected List:", expected)
    print("Actual List:", actual)

    if actual is None:

        return {
            "passed": False,
            "reason": "Could not identify the sorted list in output.",
            "feedback": "Print the sorted list in Python list format."
        }

    if actual == expected:

        return {
            "passed": True,
            "reason": f"Expected {expected}, actual {actual}.",
            "feedback": ""
        }

    return {
        "passed": False,
        "reason": f"Expected {expected}, but received {actual}.",
        "feedback": f"Correct the sorting algorithm. Expected: {expected}."
    }


# ==========================================
# MAIN VERIFICATION AGENT
# ==========================================

def verify_output(
    user_prompt,
    analysis,
    generated_code,
    execution_result
):

    print("\n========== VERIFICATION AGENT ==========")

    # ======================================
    # STEP 1: CHECK EXECUTION STATUS
    # ======================================

    if not execution_result["success"]:

        return {
            "passed": False,
            "reason": "Code execution failed.",
            "feedback": execution_result["output"]
        }

    output = execution_result["output"].strip()

    print("Execution Output:", output)

    # ======================================
    # STEP 2: VERIFY CALCULATIONS
    # ======================================

    if analysis["task_type"] == "calculation":

        print("Using independent calculation verification.")

        expected = analysis["expected_output"]

        if expected is None:

            return {
                "passed": False,
                "reason": "Expected result could not be calculated.",
                "feedback": "Check the operation and operands."
            }

        numbers = re.findall(
            r'(?<![\w.])-?\d+(?:\.\d+)?',
            output
        )

        if not numbers:

            return {
                "passed": False,
                "reason": "No numerical result found.",
                "feedback": "Print the numerical result."
            }

        try:

            actual = float(numbers[-1])

            if abs(expected - actual) < 0.000001:

                return {
                    "passed": True,
                    "reason": f"Expected {expected}, actual {actual}.",
                    "feedback": ""
                }

            return {
                "passed": False,
                "reason": f"Expected {expected}, but received {actual}.",
                "feedback": f"Expected result: {expected}."
            }

        except ValueError:

            return {
                "passed": False,
                "reason": "Could not interpret numerical output.",
                "feedback": "Print a valid numerical result."
            }

    # ======================================
    # STEP 3: VERIFY BINARY SEARCH
    # ======================================

    if analysis["task_type"] == "binary_search":

        print("Using independent binary search verification.")

        return verify_binary_search(analysis, output)

    # ======================================
    # STEP 4: VERIFY MERGE SORT
    # ======================================

    if analysis["task_type"] == "merge_sort":

        print("Using independent merge sort verification.")

        return verify_merge_sort(analysis, output)

    # ======================================
    # STEP 5: LLM VERIFICATION FOR OTHER TASKS
    # ======================================

    print("Using LLM-based verification.")

    instruction = f"""
    You are a Verification Agent.

    Verify the generated code and execution result.

    User request: {user_prompt}

    Analyzer result: {analysis}

    Generated code: {generated_code}

    Execution result: {execution_result}

    Return:
    VERDICT: PASS or FAIL
    REASON: Explanation
    FEEDBACK: Suggestions for correction

    Be careful not to report incorrect programming logic.
    Only return PASS when the code and result are correct.
    """

    response = llm.invoke(instruction)

    result = response.content

    # Strictly check the verdict line
    verdict_match = re.search(
        r'^\s*(?:\*\*)?VERDICT(?:\*\*)?\s*:\s*(PASS|FAIL)\b',
        result,
        re.IGNORECASE | re.MULTILINE
    )

    passed = (
        verdict_match is not None
        and verdict_match.group(1).upper() == "PASS"
    )

    return {
        "passed": passed,
        "reason": result,
        "feedback": "" if passed else result
    }
