
import re
import ast


# ==========================================
# BUILD STANDARD INPUT DATA
# ==========================================

def build_input_data(analysis):

    task_type = analysis.get("task_type")

    # Addition
    if task_type == "calculation":

        return {
            "task_type": "calculation",
            "operation": analysis.get("operation"),
            "operands": analysis.get("operands")
        }

    # Merge sort
    elif task_type == "merge_sort":

        return {
            "task_type": "merge_sort",
            "numbers": analysis.get("operands")
        }

    # Binary search
    elif task_type == "binary_search":

        return {
            "task_type": "binary_search",
            "search_list": analysis.get("search_list"),
            "target": analysis.get("target")
        }

    return None


# ==========================================
# CREATE METAMORPHIC TEST CASE
# ==========================================

def create_metamorphic_case(analysis):

    task_type = analysis.get("task_type")

    # --------------------------------------
    # ADDITION COMMUTATIVITY
    # --------------------------------------

    if task_type == "calculation":

        operands = analysis.get("operands")

        if (
            analysis.get("operation") == "add"
            and operands is not None
            and len(operands) == 2
        ):

            return {
                "input_data": {
                    "task_type": "calculation",
                    "operation": "add",
                    "operands": [
                        operands[1],
                        operands[0]
                    ]
                },
                "relation": "addition_commutativity"
            }

    # --------------------------------------
    # SORTING ORDER INVARIANCE
    # --------------------------------------

    elif task_type == "merge_sort":

        numbers = analysis.get("operands")

        if numbers is not None and len(numbers) > 1:

            return {
                "input_data": {
                    "task_type": "merge_sort",
                    "numbers": list(reversed(numbers))
                },
                "relation": "sorting_order_invariance"
            }

    # --------------------------------------
    # BINARY SEARCH INDEX INVARIANCE
    # --------------------------------------

    elif task_type == "binary_search":

        search_list = analysis.get("search_list")
        target = analysis.get("target")

        if search_list is not None and target is not None:

            if len(search_list) == 0:
                return None

            transformed_list = list(search_list)

            # Add a number larger than the current maximum.
            # The target's index should remain unchanged.
            transformed_list.append(max(transformed_list) + 1)

            return {
                "input_data": {
                    "task_type": "binary_search",
                    "search_list": transformed_list,
                    "target": target
                },
                "relation": "binary_search_index_invariance"
            }

    return None


# ==========================================
# EXTRACT NUMBER
# ==========================================

def extract_number(output):

    if output is None:
        return None

    numbers = re.findall(
        r"-?\d+(?:\.\d+)?",
        str(output)
    )

    if not numbers:
        return None

    return float(numbers[-1])


# ==========================================
# EXTRACT LIST
# ==========================================

def extract_list(output):

    if output is None:
        return None

    matches = re.findall(
        r"\[[^\]]*\]",
        str(output)
    )

    for match in reversed(matches):

        try:

            result = ast.literal_eval(match)

            if isinstance(result, list):
                return result

        except (ValueError, SyntaxError):
            continue

    return None


# ==========================================
# EXTRACT BINARY SEARCH INDEX
# ==========================================

def extract_search_index(output):

    if output is None:
        return None

    text = str(output).strip().lower()

    if (
        "not found" in text
        or "not present" in text
    ):

        return -1

    patterns = [
        r"index\s*(?:is|:|=)?\s*(-?\d+)",
        r"found\s+at\s+(-?\d+)"
    ]

    for pattern in patterns:

        match = re.search(pattern, text)

        if match:
            return int(match.group(1))

    if re.fullmatch(r"-?\d+", text):

        return int(text)

    return None


# ==========================================
# CHECK METAMORPHIC RELATION
# ==========================================

def check_metamorphic_relation(
    relation,
    original_output,
    transformed_output
):

    # --------------------------------------
    # ADDITION COMMUTATIVITY
    # --------------------------------------

    if relation == "addition_commutativity":

        original_number = extract_number(original_output)

        transformed_number = extract_number(
            transformed_output
        )

        if (
            original_number is None
            or transformed_number is None
        ):

            return {
                "passed": False,
                "reason": "Could not extract addition results."
            }

        passed = abs(
            original_number - transformed_number
        ) < 1e-9

        return {
            "passed": passed,
            "reason": (
                "Addition commutativity relation satisfied."
                if passed
                else "Addition results differ after swapping operands."
            )
        }

    # --------------------------------------
    # SORTING ORDER INVARIANCE
    # --------------------------------------

    elif relation == "sorting_order_invariance":

        original_list = extract_list(original_output)

        transformed_list = extract_list(
            transformed_output
        )

        if (
            original_list is None
            or transformed_list is None
        ):

            return {
                "passed": False,
                "reason": "Could not extract sorted lists."
            }

        passed = original_list == transformed_list

        return {
            "passed": passed,
            "reason": (
                "Sorting order invariance relation satisfied."
                if passed
                else "Sorting results differ for reversed input."
            )
        }

    # --------------------------------------
    # BINARY SEARCH INDEX INVARIANCE
    # --------------------------------------

    elif relation == "binary_search_index_invariance":

        original_index = extract_search_index(
            original_output
        )

        transformed_index = extract_search_index(
            transformed_output
        )

        if (
            original_index is None
            or transformed_index is None
        ):

            return {
                "passed": False,
                "reason": "Could not extract binary search indices."
            }

        passed = original_index == transformed_index

        return {
            "passed": passed,
            "reason": (
                "Binary search index invariance relation satisfied."
                if passed
                else "Binary search index changed after adding a larger element."
            )
        }

    return {
        "passed": False,
        "reason": f"Unsupported relation: {relation}"
    }
