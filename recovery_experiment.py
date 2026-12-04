
import csv
import statistics

import code_generator_agent
from agent_workflow import run_agent_system

REPEATS = 10

TASK = "Perform binary search for 20 in the sorted list [10, 15, 20, 25]."

results = []

for run_number in range(1, REPEATS + 1):

    print(f"\n========== RECOVERY RUN {run_number}/{REPEATS} ==========")

    code_generator_agent.reset_error_injection()

    try:
        result = run_agent_system(TASK)

        injected = code_generator_agent.error_injected
        history = result.get("attempt_history", [])

        first_attempt_failed = (
            len(history) > 0
            and history[0].get("final_passed") is False
        )

        recovered = (
            injected
            and first_attempt_failed
            and result.get("status") == "passed"
            and result.get("attempt", 0) > 1
        )

        record = {
            "run": run_number,
            "error_injected": injected,
            "first_attempt_failed": first_attempt_failed,
            "final_status": result.get("status", "unknown"),
            "attempts": result.get("attempt", 0),
            "recovered": recovered,
            "execution_time": result.get("execution_time", 0)
        }

        results.append(record)
        print(record)

    except Exception as error:
        print("Experiment error:", error)

        results.append({
            "run": run_number,
            "error_injected": code_generator_agent.error_injected,
            "first_attempt_failed": False,
            "final_status": "error",
            "attempts": 0,
            "recovered": False,
            "execution_time": 0
        })


# Save results
with open("recovery_experiment_results.csv", "w",
          newline="", encoding="utf-8") as file:

    writer = csv.DictWriter(file, fieldnames=results[0].keys())
    writer.writeheader()
    writer.writerows(results)


# Calculate metrics
total = len(results)
injected_runs = sum(r["error_injected"] for r in results)
initial_failures = sum(r["first_attempt_failed"] for r in results)
recovered_runs = sum(r["recovered"] for r in results)

recovery_rate = (
    recovered_runs / initial_failures * 100
    if initial_failures else 0
)

average_attempts = statistics.mean(r["attempts"] for r in results)

print("\n========== ERROR RECOVERY SUMMARY ==========")
print("Total runs:", total)
print("Errors injected:", injected_runs)
print("Initial failures:", initial_failures)
print("Recovered runs:", recovered_runs)
print("Unrecovered injected runs:", injected_runs - recovered_runs)
print("Recovery rate:", round(recovery_rate, 2), "%")
print("Average attempts:", round(average_attempts, 2))
print("CSV saved: recovery_experiment_results.csv")
