
from agent_workflow import run_agent_system


def main():

    print("\n========================================")
    print("       AGENTIC AI RELIABILITY TEST")
    print("========================================")

    prompt = "Perform binary search for 20 in the sorted list [10, 15, 20, 25]."

    print("\nUser Task:")
    print(prompt)

    print("\nStarting Agent Workflow...\n")

    result = run_agent_system(prompt)

    print("\n========================================")
    print("           TEST FINISHED")
    print("========================================")


if __name__ == "__main__":
    main()
