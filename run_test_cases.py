
import csv
import ast
import re

from test_cases import test_cases
from agent_workflow import run_agent_system


def compare_outputs(actual, expected):
    actual = str(actual).strip()
    expected = str(expected).strip()

    # 1. Compare numeric outputs
    try:
        return float(actual) == float(expected)
    except ValueError:
        pass

    # 2. Compare list outputs
    try:
        return ast.literal_eval(actual) == ast.literal_eval(expected)
    except (ValueError, SyntaxError):
        pass

    # 3. Compare binary search results by meaning
    def search_result(text):
        text = text.lower()

        match = re.search(
            r"(?:element|target)\s+(-?\d+)\s+found at index\s+(-?\d+)",
            text
        )

        if match:
            return (
                "found",
                int(match.group(1)),
                int(match.group(2))
            )

        if "not found" in text:
            match = re.search(
                r"(?:element|target)\s+(-?\d+)",
                text
            )

            if match:
                return ("not_found", int(match.group(1)))

        return None

    actual_search = search_result(actual)
    expected_search = search_result(expected)

    if actual_search is not None and expected_search is not None:
        return actual_search == expected_search

    # 4. Compare other text outputs
    return actual == expected


results = []

print("\n========== AUTOMATED TESTING STARTED ==========")

for case in test_cases:

    print("\n----------------------------------------")
    print("Running:", case["id"])
    print("Input:", case["input"])

    try:
        result = run_agent_system(case["input"])

        actual_output = result.get(
            "execution_result", {}
        ).get("output", "")

        expected_output = case["expected"]

        passed = (
            result.get("status") == "passed"
            and compare_outputs(actual_output, expected_output)
        )

        test_status = "PASS" if passed else "FAIL"

        record = {
            "test_id": case["id"],
            "category": case["category"],
            "input": case["input"],
            "expected_output": expected_output,
            "actual_output": actual_output,
            "status": test_status,
            "attempts": result.get("attempt", 0),
            "oracle_passed": result.get(
                "oracle_verification", {}
            ).get("passed", False),
            "metamorphic_passed": result.get(
                "metamorphic_verification", {}
            ).get("passed", False),
            "execution_time": result.get("execution_time", 0)
        }

    except Exception as error:
        record = {
            "test_id": case["id"],
            "category": case["category"],
            "input": case["input"],
            "expected_output": case["expected"],
            "actual_output": str(error),
            "status": "ERROR",
            "attempts": 0,
            "oracle_passed": False,
            "metamorphic_passed": False,
            "execution_time": 0
        }

    results.append(record)

    print("Expected:", record["expected_output"])
    print("Actual:", record["actual_output"])
    print("Test Result:", record["status"])


# 5. Save results to CSV
filename = "test_case_results.csv"

with open(filename, "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=results[0].keys()
    )

    writer.writeheader()
    writer.writerows(results)


# 6. Display final summary
total = len(results)

passed_count = sum(
    1 for r in results if r["status"] == "PASS"
)

failed_count = sum(
    1 for r in results if r["status"] == "FAIL"
)

error_count = sum(
    1 for r in results if r["status"] == "ERROR"
)

print("\n========== FINAL TEST SUMMARY ==========")
print("Total Test Cases:", total)
print("Passed:", passed_count)
print("Failed:", failed_count)
print("Errors:", error_count)

if total > 0:
    print(
        "Success Rate:",
        round(passed_count / total * 100, 2),
        "%"
    )

print("Results saved to:", filename)
