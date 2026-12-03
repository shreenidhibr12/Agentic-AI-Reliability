
test_cases = [
    # Addition test cases
    {
        "id": "TC01",
        "category": "addition",
        "input": "Add 10 and 20.",
        "expected": "30"
    },
    {
        "id": "TC02",
        "category": "addition",
        "input": "Add 50 and 25.",
        "expected": "75"
    },
    {
        "id": "TC03",
        "category": "addition",
        "input": "Add -10 and 5.",
        "expected": "-5"
    },
    {
        "id": "TC04",
        "category": "addition",
        "input": "Add 0 and 100.",
        "expected": "100"
    },

    # Sorting test cases
    {
        "id": "TC05",
        "category": "sorting",
        "input": "Perform merge sort on the list [8, 2, 5, 1].",
        "expected": "[1, 2, 5, 8]"
    },
    {
        "id": "TC06",
        "category": "sorting",
        "input": "Perform merge sort on the list [9, 3, 7, 1].",
        "expected": "[1, 3, 7, 9]"
    },
    {
        "id": "TC07",
        "category": "sorting",
        "input": "Perform merge sort on the list [4, 4, 2, 1].",
        "expected": "[1, 2, 4, 4]"
    },
    {
        "id": "TC08",
        "category": "sorting",
        "input": "Perform merge sort on the list [5].",
        "expected": "[5]"
    },

    # Searching test cases
    {
        "id": "TC09",
        "category": "searching",
        "input": "Perform binary search for 20 in the sorted list [10, 15, 20, 25].",
        "expected": "Element 20 found at index 2."
    },
    {
        "id": "TC10",
        "category": "searching",
        "input": "Perform binary search for 5 in the sorted list [1, 3, 5, 7].",
        "expected": "Element 5 found at index 2."
    },
    {
        "id": "TC11",
        "category": "searching",
        "input": "Perform binary search for 12 in the sorted list [2, 4, 6, 8].",
        "expected": "Element 12 not found in the list."
    },
    {
        "id": "TC12",
        "category": "searching",
        "input": "Perform binary search for 10 in the sorted list [10].",
        "expected": "Element 10 found at index 0."
    }
]


if __name__ == "__main__":
    print("TOTAL TEST CASES:", len(test_cases))

    for case in test_cases:
        print(
            case["id"],
            "|",
            case["category"],
            "|",
            case["input"],
            "| Expected:",
            case["expected"]
        )
