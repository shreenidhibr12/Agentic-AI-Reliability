
from metamorphic_testing import (
    create_metamorphic_case,
    check_metamorphic_relation
)


# ==========================================
# TEST 1: ADDITION
# ==========================================

print("\n========== ADDITION TEST ==========")

analysis = {
    "task_type": "calculation",
    "operation": "add",
    "operands": [10, 20]
}

case = create_metamorphic_case(analysis)

print("Transformed Task:", case["prompt"])

result = check_metamorphic_relation(
    case["relation"],
    "30",
    "30"
)

print("Verification:", result)


# ==========================================
# TEST 2: SORTING
# ==========================================

print("\n========== SORTING TEST ==========")

analysis = {
    "task_type": "merge_sort",
    "operands": [5, 2, 8, 1]
}

case = create_metamorphic_case(analysis)

print("Transformed Task:", case["prompt"])

result = check_metamorphic_relation(
    case["relation"],
    "[1, 2, 5, 8]",
    "[1, 2, 5, 8]"
)

print("Verification:", result)


# ==========================================
# TEST 3: SEARCHING
# ==========================================

print("\n========== SEARCHING TEST ==========")

analysis = {
    "task_type": "binary_search",
    "target": 20,
    "search_list": [10, 15, 20, 25]
}

case = create_metamorphic_case(analysis)

print("Transformed Task:", case["prompt"])

result = check_metamorphic_relation(
    case["relation"],
    "Element found at index 2",
    "Element found at index 2"
)

print("Verification:", result)
