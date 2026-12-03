
import time
from typing import TypedDict

from langgraph.graph import StateGraph, START, END

from analyzer_agent import analyze_prompt
from code_generator_agent import generate_code
from executor import execute_code
from verification_agent import verify_output

from metamorphic_testing import (
    build_input_data,
    create_metamorphic_case,
    check_metamorphic_relation
)


# ==========================================
# AGENT STATE
# ==========================================

class AgentState(TypedDict, total=False):

    user_prompt: str
    analysis: dict
    input_data: dict

    generated_code: str
    execution_result: dict

    attempt_history: list

    oracle_verification: dict
    metamorphic_verification: dict
    metamorphic_execution: dict

    verification: dict

    feedback: str
    attempt: int
    max_attempts: int
    status: str


# ==========================================
# ANALYZER AGENT
# ==========================================

def analyzer_node(state: AgentState):

    print("\n========== ANALYZER AGENT ==========")

    analysis = analyze_prompt(state["user_prompt"])

    print("\nAnalyzer Result:")
    print(analysis)

    if not isinstance(analysis, dict) or analysis.get("error"):

        print("\nInvalid input detected.")

        return {
            "analysis": analysis if isinstance(analysis, dict) else {},
            "status": "invalid"
        }

    input_data = build_input_data(analysis)

    if input_data is None:

        print("\nUnable to create input data.")

        return {
            "analysis": analysis,
            "status": "invalid"
        }

    print("\nStandard Input Data:")
    print(input_data)

    return {
        "analysis": analysis,
        "input_data": input_data
    }


# ==========================================
# CODE GENERATOR AGENT
# ==========================================

def generator_node(state: AgentState):

    print("\n========== CODE GENERATOR AGENT ==========")

    current_attempt = state.get("attempt", 0) + 1

    print("\nAttempt Number:", current_attempt)

    feedback = state.get("feedback", "")

    generated_code = generate_code(
        state["user_prompt"],
        state["analysis"],
        feedback
    )

    print("\nGenerated Code:")
    print(generated_code)

    return {
        "generated_code": generated_code,
        "attempt": current_attempt
    }


# ==========================================
# EXECUTOR
# ==========================================

def executor_node(state: AgentState):

    print("\n========== EXECUTOR ==========")

    result = execute_code(
        state["generated_code"],
        state["input_data"]
    )

    print("\nOriginal Execution Result:")
    print(result)

    return {
        "execution_result": result
    }


# ==========================================
# BRANCH A: ORACLE VERIFICATION
# ==========================================

def oracle_verifier_node(state: AgentState):

    print("\n========== BRANCH A: ORACLE VERIFICATION ==========")

    verification = verify_output(
        state["user_prompt"],
        state["analysis"],
        state["generated_code"],
        state["execution_result"]
    )

    print("\nOracle Verification Result:")
    print(verification)

    return {
        "oracle_verification": verification
    }


# ==========================================
# BRANCH B: METAMORPHIC VERIFICATION
# ==========================================

def metamorphic_verifier_node(state: AgentState):

    print("\n========== BRANCH B: METAMORPHIC TESTING ==========")

    original_execution = state["execution_result"]

    # Do not perform metamorphic testing if original execution fails.
    if not original_execution.get("success", False):

        print("\nOriginal execution failed.")
        print("Skipping metamorphic testing.")

        return {
            "metamorphic_execution": {},
            "metamorphic_verification": {
                "passed": False,
                "skipped": True,
                "reason": (
                    "Original execution failed. "
                    "Metamorphic testing was skipped."
                ),
                "feedback": (
                    "Correct the original execution error first: "
                    + original_execution.get("output", "Unknown error")
                )
            }
        }

    # Create transformed input.
    case = create_metamorphic_case(state["analysis"])

    if case is None:

        print("\nNo metamorphic test available.")

        return {
            "metamorphic_execution": {},
            "metamorphic_verification": {
                "passed": False,
                "skipped": True,
                "reason": (
                    "Metamorphic testing is not supported "
                    "for this task."
                ),
                "feedback": ""
            }
        }

    transformed_input = case["input_data"]
    relation = case["relation"]

    print("\nOriginal Input:")
    print(state["input_data"])

    print("\nTransformed Input:")
    print(transformed_input)

    print("\nMetamorphic Relation:")
    print(relation)

    # IMPORTANT:
    # Execute the SAME generated program.
    # Do not call generate_code() again here.

    transformed_execution = execute_code(
        state["generated_code"],
        transformed_input
    )

    print("\nTransformed Execution Result:")
    print(transformed_execution)

    if not transformed_execution.get("success", False):

        return {
            "metamorphic_execution": transformed_execution,
            "metamorphic_verification": {
                "passed": False,
                "skipped": False,
                "reason": "Transformed input execution failed.",
                "feedback": (
                    "The generated program failed with transformed "
                    "input: "
                    + transformed_execution.get("output", "Unknown error")
                )
            }
        }

    # Compare original and transformed outputs.
    result = check_metamorphic_relation(
        relation,
        original_execution["output"],
        transformed_execution["output"]
    )

    print("\nMetamorphic Verification Result:")
    print(result)

    passed = result.get("passed", False)

    feedback = ""

    if not passed:
        feedback = (
            "Metamorphic testing failed. "
            + result.get("reason", "Review the generated program.")
        )

    return {
        "metamorphic_execution": transformed_execution,
        "metamorphic_verification": {
            "passed": passed,
            "skipped": False,
            "reason": result.get("reason", ""),
            "feedback": feedback
        }
    }


# ==========================================
# COMBINE VERIFICATION RESULTS
# ==========================================

def combine_verification_node(state: AgentState):

    print("\n========== COMBINING VERIFICATION RESULTS ==========")

    oracle = state["oracle_verification"]
    metamorphic = state["metamorphic_verification"]

    oracle_passed = oracle.get("passed", False)

    metamorphic_skipped = metamorphic.get("skipped", False)
    metamorphic_passed = metamorphic.get("passed", False)

    # If metamorphic testing is skipped,
    # Oracle verification decides the result.
    if metamorphic_skipped:

        final_passed = oracle_passed

    else:

        final_passed = oracle_passed and metamorphic_passed

    feedback_parts = []

    if not oracle_passed:

        oracle_feedback = oracle.get(
            "feedback",
            oracle.get("reason", "Oracle verification failed.")
        )

        feedback_parts.append(
            "Oracle verification failed: " + str(oracle_feedback)
        )

    if not metamorphic_passed and not metamorphic_skipped:

        feedback_parts.append(
            "Metamorphic verification failed: "
            + str(
                metamorphic.get(
                    "feedback",
                    metamorphic.get("reason", "Unknown error.")
                )
            )
        )

    feedback = "\n".join(feedback_parts)

    if final_passed and not metamorphic_skipped:

        reason = (
            "Oracle and metamorphic verification passed."
        )

    elif final_passed:

        reason = (
            "Oracle verification passed. "
            "Metamorphic testing was skipped."
        )

    else:

        reason = (
            "One or more verification branches failed."
        )

    combined = {
        "passed": final_passed,
        "oracle_passed": oracle_passed,
        "metamorphic_passed": metamorphic_passed,
        "metamorphic_skipped": metamorphic_skipped,
        "reason": reason,
        "feedback": feedback
    }

    print("\nCombined Verification:")
    print(combined)

    # ======================================
    # UPDATE ATTEMPT HISTORY
    # ======================================

    attempt_record = {
        "attempt": state.get("attempt", 0),
        "oracle_passed": oracle_passed,
        "metamorphic_passed": metamorphic_passed,
        "metamorphic_skipped": metamorphic_skipped,
        "final_passed": final_passed,
        "reason": reason
    }

    history = state.get("attempt_history", [])

    updated_history = history + [attempt_record]

    return {
        "verification": combined,
        "status": "passed" if final_passed else "failed",
        "feedback": feedback,
        "attempt_history": updated_history
    }


# ==========================================
# ROUTING AFTER ANALYSIS
# ==========================================

def route_after_analysis(state: AgentState):

    if state.get("status") == "invalid":

        return "finish"

    return "generate"


# ==========================================
# RETRY DECISION
# ==========================================

def check_result(state: AgentState):

    print("\n========== WORKFLOW DECISION ==========")

    print("Current Attempt:", state.get("attempt", 0))
    print("Maximum Attempts:", state.get("max_attempts", 3))
    print("Current Status:", state.get("status"))

    if state.get("status") == "passed":

        print("\nVerification passed.")

        return "finish"

    if state.get("attempt", 0) >= state.get("max_attempts", 3):

        print("\nMaximum attempts reached.")

        return "finish"

    print("\nVerification failed.")
    print("Sending feedback to Code Generator.")

    return "retry"


# ==========================================
# BUILD LANGGRAPH WORKFLOW
# ==========================================

workflow = StateGraph(AgentState)

workflow.add_node("analyzer", analyzer_node)
workflow.add_node("generator", generator_node)
workflow.add_node("executor", executor_node)

workflow.add_node("oracle_verifier", oracle_verifier_node)
workflow.add_node("metamorphic_verifier", metamorphic_verifier_node)

workflow.add_node("combine_verification", combine_verification_node)


# Workflow starting point.
workflow.add_edge(START, "analyzer")


# Analyzer routing.
workflow.add_conditional_edges(
    "analyzer",
    route_after_analysis,
    {
        "generate": "generator",
        "finish": END
    }
)


# Main execution path.
workflow.add_edge("generator", "executor")


# Parallel verification branches.
workflow.add_edge("executor", "oracle_verifier")
workflow.add_edge("executor", "metamorphic_verifier")


# Join both verification branches.
workflow.add_edge("oracle_verifier", "combine_verification")
workflow.add_edge("metamorphic_verifier", "combine_verification")


# Retry or finish.
workflow.add_conditional_edges(
    "combine_verification",
    check_result,
    {
        "retry": "generator",
        "finish": END
    }
)


# Compile workflow.
agent_app = workflow.compile()


# ==========================================
# RUN COMPLETE AGENT SYSTEM
# ==========================================

def run_agent_system(prompt):

    print("\n==========================================")
    print("       AGENTIC AI SYSTEM STARTED")
    print("==========================================")

    start_time = time.time()

    initial_state = {
        "user_prompt": prompt,
        "analysis": {},
        "input_data": {},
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

    result = agent_app.invoke(initial_state)

    execution_time = round(time.time() - start_time, 2)

    result["execution_time"] = execution_time

    print("\n==========================================")
    print("                FINAL RESULT")
    print("==========================================")

    print("\nTask:", prompt)

    print("Total Attempts:", result.get("attempt", 0))

    print("Final Status:", result.get("status"))

    print("Execution Time:", execution_time, "seconds")

    if result.get("status") == "invalid":

        print("\nInvalid task or unsupported input format.")

        print("Analysis:", result.get("analysis"))

    else:

        print("\nOriginal Execution:")
        print(result.get("execution_result"))

        print("\nOracle Verification:")
        print(result.get("oracle_verification"))

        print("\nMetamorphic Verification:")
        print(result.get("metamorphic_verification"))

        print("\nTransformed Execution:")
        print(result.get("metamorphic_execution"))

        print("\nCombined Verification:")
        print(result.get("verification"))

        print("\nAttempt History:")
        print(result.get("attempt_history", []))

    print("\n==========================================")
    print("       AGENTIC AI SYSTEM FINISHED")
    print("==========================================")

    return result
