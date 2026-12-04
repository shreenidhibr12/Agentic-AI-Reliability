

# Fork: execute both verification branches
workflow.add_edge("executor", "oracle_verifier")
workflow.add_edge("executor", "metamorphic_verifier")


# Join: wait for both branches
workflow.add_edge("oracle_verifier", "combine_verification")
workflow.add_edge("metamorphic_verifier", "combine_verification")


# Retry or finish
workflow.add_conditional_edges(
    "combine_verification",
    check_result,
    {
        "retry": "generator",
        "finish": END
    }
)


# Compile workflow
agent_app = workflow.compile()


# ==========================================
# RUN COMPLETE AGENT SYSTEM
# ==========================================

def run_agent_system(prompt):

    print("\n\n==========================================")
    print("       AGENTIC AI SYSTEM STARTED")
    print("==========================================")

    start_time = time.time()

    initial_state = {
        "user_prompt": prompt,
        "analysis": {},
        "generated_code": "",
        "execution_result": {},
        "attempt_history": [],
        "oracle_verification": {},
        "metamorphic_verification": {},
        "metamorphic_execution": {},
        "verification": {},
        "feedback": "",
        "attempt": 0,
        "max_attempts": 3,
        "status": "running"
    }

    # Execute complete LangGraph workflow
    result = agent_app.invoke(initial_state)

    end_time = time.time()

    execution_time = round(end_time - start_time, 2)

    result["execution_time"] = execution_time

    # ======================================
    # FINAL RESULT
    # ======================================

    print("\n==========================================")
    print("                FINAL RESULT")
    print("==========================================")

    print("Task:", prompt)
    print("Total Attempts:", result["attempt"])
    print("Final Status:", result["status"])
    print("Execution Time:", execution_time, "seconds")

    if result["status"] == "invalid":

        print("Error:", result["analysis"]["error"])

    else:

        print("\nOriginal Execution:")
        print(result["execution_result"])

        print("\nBranch A - Oracle Verification:")
        print(result.get("oracle_verification"))

        print("\nBranch B - Metamorphic Verification:")
        print(result.get("metamorphic_verification"))

        print("\nCombined Verification:")
        print(result["verification"])

    print("\n==========================================")
    print("       AGENTIC AI SYSTEM FINISHED")
    print("==========================================")

    return result
