
import csv
import statistics

import code_generator_agent
from agent_workflow import run_agent_system


# ==========================================
# EXPERIMENT SETTINGS
# ==========================================

REPEATS = 10

TASKS = [
    "Add 10 and 20.",
    "Perform merge sort on the list [8, 2, 5, 1].",
    "Perform binary search for 20 in the sorted list [10, 15, 20, 25]."
]

all_results = []


# ==========================================
# RUN EXPERIMENT
# ==========================================

for task_number, task in enumerate(TASKS, start=1):

    print("\n========================================")
    print(f"TASK {task_number}: {task}")
    print("========================================")

    for run_number in range(1, REPEATS + 1):

        print("\n----------------------------------------")
        print(f"RUN {run_number} OF {REPEATS}")
        print("----------------------------------------")

        # Reset error injection before every run
        code_generator_agent.reset_error_injection()

        try:

            # Execute complete agent workflow
            result = run_agent_system(task)

            # Check whether an error was injected
            injected = code_generator_agent.error_injected

            # Get attempt history
            attempt_history = result.get("attempt_history", [])

            # Get verification results
            oracle = result.get("oracle_verification", {})
            metamorphic = result.get("metamorphic_verification", {})

            # Get final execution output
            execution_result = result.get("execution_result", {})
            final_output = execution_result.get("output", "")

            # Check first-attempt result
            first_attempt_passed = (
                len(attempt_history) > 0
                and attempt_history[0].get("final_passed") is True
            )

            # Store results
            record = {
                "task": task,
                "task_number": task_number,
                "run_number": run_number,
                "error_injected": injected,
                "status": result.get("status", "unknown"),
                "attempts": result.get("attempt", 0),
                "execution_time": result.get("execution_time", 0),
                "first_attempt_passed": first_attempt_passed,
                "oracle_passed": oracle.get("passed", False),
                "metamorphic_passed": metamorphic.get("passed", False),
                "metamorphic_skipped": metamorphic.get("skipped", False),
                "final_output": final_output
            }

            all_results.append(record)

            print("\nRUN RESULT:")
            print(record)

        except Exception as error:

            print("\nEXPERIMENT ERROR:")
            print(error)

            all_results.append({
                "task": task,
                "task_number": task_number,
                "run_number": run_number,
                "error_injected": code_generator_agent.error_injected,
                "status": "error",
                "attempts": 0,
                "execution_time": 0,
                "first_attempt_passed": False,
                "oracle_passed": False,
                "metamorphic_passed": False,
                "metamorphic_skipped": True,
                "final_output": str(error)
            })


# ==========================================
# SAVE RESULTS TO CSV
# ==========================================

filename = "repeated_run_results.csv"

if all_results:

    with open(
        filename,
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=all_results[0].keys()
        )

        writer.writeheader()
        writer.writerows(all_results)

    print("\nResults saved to:", filename)


# ==========================================
# CALCULATE OVERALL METRICS
# ==========================================

total_runs = len(all_results)

successful_runs = sum(
    result["status"] == "passed"
    for result in all_results
)

failed_runs = total_runs - successful_runs

success_rate = (
    successful_runs / total_runs * 100
    if total_runs > 0 else 0
)

average_attempts = (
    statistics.mean(
        result["attempts"] for result in all_results
    )
    if total_runs > 0 else 0
)

average_execution_time = (
    statistics.mean(
        result["execution_time"] for result in all_results
    )
    if total_runs > 0 else 0
)

first_attempt_successes = sum(
    result["first_attempt_passed"]
    for result in all_results
)

first_attempt_success_rate = (
    first_attempt_successes / total_runs * 100
    if total_runs > 0 else 0
)

# Count unique outputs for each task
consistency_results = []

for task in TASKS:

    task_results = [
        result for result in all_results
        if result["task"] == task
        and result["status"] == "passed"
    ]

    outputs = [
        result["final_output"]
        for result in task_results
    ]

    unique_outputs = set(outputs)

    consistency = (
        len(task_results) / REPEATS * 100
        if REPEATS > 0 else 0
    )

    output_consistency = (
        100 / len(unique_outputs)
        if len(unique_outputs) == 1 and len(task_results) == REPEATS
        else (
            len(task_results) / REPEATS * 100
            if REPEATS > 0 else 0
        )
    )

    consistency_results.append({
        "task": task,
        "successful_runs": len(task_results),
        "unique_outputs": len(unique_outputs),
        "output_consistency": output_consistency
    })


# ==========================================
# DISPLAY FINAL SUMMARY
# ==========================================

print("\n")
print("========================================")
print("     REPEATED-RUN EXPERIMENT SUMMARY")
print("========================================")

print("Total Runs:", total_runs)
print("Successful Runs:", successful_runs)
print("Failed Runs:", failed_runs)
print("Success Rate:", round(success_rate, 2), "%")

print("----------------------------------------")

print("First Attempt Successes:", first_attempt_successes)
print(
    "First Attempt Success Rate:",
    round(first_attempt_success_rate, 2),
    "%"
)

print("Average Attempts:", round(average_attempts, 2))
print(
    "Average Execution Time:",
    round(average_execution_time, 2),
    "seconds"
)

print("----------------------------------------")
print("TASK-WISE CONSISTENCY")
print("----------------------------------------")

for item in consistency_results:

    print("\nTask:", item["task"])
    print("Successful Runs:", item["successful_runs"], "/", REPEATS)
    print("Unique Outputs:", item["unique_outputs"])
    print(
        "Output Consistency:",
        round(item["output_consistency"], 2),
        "%"
    )

print("----------------------------------------")
print("CSV File:", filename)
print("========================================")
