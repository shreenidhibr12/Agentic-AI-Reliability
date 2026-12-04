
import csv
import io
import statistics

import streamlit as st
from agent_workflow import run_agent_system


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Agentic AI Reliability System",
    page_icon="🤖",
    layout="wide"
)

st.title("🤖 Agentic AI Reliability System")

st.caption(
    "LLM-based Code Generation, Execution, "
    "Oracle Verification and Metamorphic Testing"
)


# ==========================================
# SESSION STATE
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "performance_records" not in st.session_state:
    st.session_state.performance_records = []


# ==========================================
# HELPER FUNCTIONS
# ==========================================

def verification_label(value, skipped=False):

    if skipped:
        return "Skipped"

    if value is True:
        return "Passed"

    if value is False:
        return "Failed"

    return "Unavailable"


def records_to_csv(records):

    if not records:
        return ""

    output = io.StringIO()

    writer = csv.DictWriter(
        output,
        fieldnames=list(records[0].keys())
    )

    writer.writeheader()
    writer.writerows(records)

    return output.getvalue()


# ==========================================
# DISPLAY PREVIOUS CONVERSATION
# ==========================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ==========================================
# USER INPUT
# ==========================================

prompt = st.chat_input("Enter your programming task...")


if prompt:

    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # ======================================
    # ASSISTANT RESPONSE
    # ======================================

    with st.chat_message("assistant"):

        try:

            with st.spinner(
                "🤖 Agents are processing your task..."
            ):

                result = run_agent_system(prompt)

            if not isinstance(result, dict):

                raise ValueError(
                    "Workflow did not return a valid result dictionary."
                )

            # ==================================
            # EXTRACT RESULTS
            # ==================================

            status = result.get("status", "unknown")

            analysis = result.get("analysis", {})

            generated_code = result.get(
                "generated_code", ""
            )

            execution_result = result.get(
                "execution_result", {}
            )

            verification = result.get(
                "verification", {}
            )

            oracle = result.get(
                "oracle_verification", {}
            )

            metamorphic = result.get(
                "metamorphic_verification", {}
            )

            transformed_execution = result.get(
                "metamorphic_execution", {}
            )

            attempts = result.get("attempt", 0)

            execution_time = result.get(
                "execution_time", 0
            )

            execution_output = execution_result.get(
                "output",
                "No execution output available."
            )

            oracle_status = verification_label(
                oracle.get("passed") if oracle else None
            )

            metamorphic_status = verification_label(
                metamorphic.get("passed") if metamorphic else None,
                skipped=metamorphic.get("skipped", False)
            )

            combined_status = verification_label(
                verification.get("passed") if verification else None
            )

            # ==================================
            # STORE PERFORMANCE RECORD
            # ==================================

            record = {

                "Task": prompt,

                "Status": status.upper(),

                "Attempts": attempts,

                "Retries": max(attempts - 1, 0),

                "Execution Time (sec)": execution_time,

                "Execution": (
                    "Passed"
                    if execution_result.get("success")
                    else "Failed"
                ),

                "Oracle": oracle_status,

                "Metamorphic": metamorphic_status,

                "Combined Verification": combined_status,

                "First Attempt Success": (
                    "Yes"
                    if status == "passed" and attempts == 1
                    else "No"
                ),

                "Output": str(execution_output)
            }

            st.session_state.performance_records.append(record)

            # ==================================
            # 1. ANALYZER AGENT
            # ==================================

            st.divider()

            st.header("1. Analyzer Agent")

            st.write("Task Analysis")

            st.json(analysis)

            # ==================================
            # INVALID TASK
            # ==================================

            if status == "invalid":

                st.error("Invalid task detected.")

                st.write(
                    "Reason:",
                    analysis.get("error", "Unknown error")
                )

            else:

                # ==================================
                # 2. CODE GENERATOR
                # ==================================

                st.divider()

                st.header("2. Code Generator Agent")

                if generated_code:

                    st.code(
                        generated_code,
                        language="python"
                    )

                else:

                    st.warning("No generated code available.")

                # ==================================
                # 3. EXECUTOR
                # ==================================

                st.divider()

                st.header("3. Executor")

                if execution_result.get("success"):

                    st.success("Code executed successfully.")

                else:

                    st.error("Code execution failed.")

                st.subheader("Execution Output")

                st.code(str(execution_output))

                # ==================================
                # 4. ORACLE VERIFICATION
                # ==================================

                st.divider()

                st.header("4. Oracle Verification")

                if oracle:

                    if oracle.get("passed"):

                        st.success(
                            "Oracle Verification Passed"
                        )

                    else:

                        st.error(
                            "Oracle Verification Failed"
                        )

                    st.write(
                        oracle.get(
                            "reason",
                            "No reason provided."
                        )
                    )

                else:

                    st.info(
                        "Oracle verification details are unavailable."
                    )

                # ==================================
                # 5. METAMORPHIC VERIFICATION
                # ==================================

                st.divider()

                st.header("5. Metamorphic Verification")

                if metamorphic:

                    if metamorphic.get("skipped"):

                        st.warning(
                            "Metamorphic testing was skipped."
                        )

                    elif metamorphic.get("passed"):

                        st.success(
                            "Metamorphic Verification Passed"
                        )

                    else:

                        st.error(
                            "Metamorphic Verification Failed"
                        )

                    st.write(
                        metamorphic.get(
                            "reason",
                            "No reason provided."
                        )
                    )

                else:

                    st.info(
                        "Metamorphic verification details are unavailable."
                    )

                # ==================================
                # TRANSFORMED EXECUTION
                # ==================================

                with st.expander(
                    "View Transformed Execution Details"
                ):

                    st.write(transformed_execution)

                # ==================================
                # 6. COMBINED VERIFICATION
                # ==================================

                st.divider()

                st.header("6. Combined Verification")

                if verification.get("passed"):

                    st.success(
                        "Both applicable verification checks passed."
                    )

                else:

                    st.error(
                        "Combined verification failed."
                    )

                st.json(verification)

            # ==================================
            # 7. FINAL RESULT
            # ==================================

            st.divider()

            st.header("7. Final Result")

            col1, col2, col3 = st.columns(3)

            with col1:

                st.metric(
                    "Final Status",
                    status.upper()
                )

            with col2:

                st.metric(
                    "Total Attempts",
                    attempts
                )

            with col3:

                st.metric(
                    "Execution Time",
                    f"{execution_time:.2f} sec"
                    if isinstance(execution_time, (int, float))
                    else str(execution_time)
                )

            if status == "passed":

                st.success(
                    "🎉 Task completed and verified successfully!"
                )

            elif status == "invalid":

                st.error(
                    "Task was rejected by the Analyzer."
                )

            else:

                st.error(
                    "Task could not be verified within the allowed attempts."
                )

            # ==================================
            # 8. CURRENT TASK PERFORMANCE MATRIX
            # ==================================

            st.divider()

            st.header("8. Current Task Performance Matrix")

            current_metrics = [

                {
                    "Performance Metric": "Final Status",
                    "Result": status.upper()
                },

                {
                    "Performance Metric": "Code Execution",
                    "Result": record["Execution"]
                },

                {
                    "Performance Metric": "Oracle Verification",
                    "Result": oracle_status
                },

                {
                    "Performance Metric": "Metamorphic Verification",
                    "Result": metamorphic_status
                },

                {
                    "Performance Metric": "Combined Verification",
                    "Result": combined_status
                },

                {
                    "Performance Metric": "Total Attempts",
                    "Result": attempts
                },

                {
                    "Performance Metric": "Retry Count",
                    "Result": record["Retries"]
                },

                {
                    "Performance Metric": "Execution Time (seconds)",
                    "Result": execution_time
                },

                {
                    "Performance Metric": "First Attempt Success",
                    "Result": record["First Attempt Success"]
                }
            ]

            st.dataframe(
                current_metrics,
                use_container_width=True,
                hide_index=True
            )

            # ==================================
            # ATTEMPT HISTORY
            # ==================================

            with st.expander("View Attempt History"):

                st.write(
                    result.get("attempt_history", [])
                )

            # ==================================
            # SAVE ASSISTANT RESPONSE
            # ==================================

            answer = f"""
**Final Status:** {status.upper()}

**Execution Output:**
{execution_output}

**Total Attempts:** {attempts}

**Execution Time:** {execution_time} seconds

**Oracle Verification:** {oracle_status}

**Metamorphic Verification:** {metamorphic_status}

**Combined Verification:** {combined_status}
"""

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as e:

            st.error(
                "An error occurred in the application."
            )

            st.exception(e)

            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Application error: {str(e)}"
            })


# ==========================================
# OVERALL PERFORMANCE DASHBOARD
# ==========================================

if st.session_state.performance_records:

    st.divider()

    st.header("📊 Overall Performance Dashboard")

    st.caption(
        "Metrics below are calculated from tasks executed "
        "in the current Streamlit session. They are separate "
        "from the 10-run and 30-run research experiments."
    )

    records = st.session_state.performance_records

    total_tasks = len(records)

    successful_tasks = sum(
        row["Status"] == "PASSED"
        for row in records
    )

    failed_tasks = total_tasks - successful_tasks

    success_rate = (
        successful_tasks / total_tasks * 100
    )

    average_attempts = statistics.mean(
        row["Attempts"]
        for row in records
    )

    average_time = statistics.mean(
        row["Execution Time (sec)"]
        for row in records
    )

    first_attempt_successes = sum(
        row["First Attempt Success"] == "Yes"
        for row in records
    )

    first_attempt_rate = (
        first_attempt_successes / total_tasks * 100
    )

    # ==================================
    # PERFORMANCE CARDS
    # ==================================

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Tasks Executed",
        total_tasks
    )

    c2.metric(
        "Task Success Rate",
        f"{success_rate:.2f}%"
    )

    c3.metric(
        "Average Attempts",
        f"{average_attempts:.2f}"
    )

    c4.metric(
        "Average Execution Time",
        f"{average_time:.2f} sec"
    )

    c5, c6 = st.columns(2)

    c5.metric(
        "Successful Tasks",
        successful_tasks
    )

    c6.metric(
        "First Attempt Success Rate",
        f"{first_attempt_rate:.2f}%"
    )

    # ==================================
    # OVERALL PERFORMANCE MATRIX
    # ==================================

    st.subheader("Overall Performance Matrix")

    summary = [

        {
            "Metric": "Total Tasks",
            "Value": total_tasks
        },

        {
            "Metric": "Successful Tasks",
            "Value": successful_tasks
        },

        {
            "Metric": "Failed / Unverified Tasks",
            "Value": failed_tasks
        },

        {
            "Metric": "Task Success Rate",
            "Value": f"{success_rate:.2f}%"
        },

        {
            "Metric": "First Attempt Successes",
            "Value": first_attempt_successes
        },

        {
            "Metric": "First Attempt Success Rate",
            "Value": f"{first_attempt_rate:.2f}%"
        },

        {
            "Metric": "Average Attempts",
            "Value": f"{average_attempts:.2f}"
        },

        {
            "Metric": "Average Execution Time",
            "Value": f"{average_time:.2f} seconds"
        }
    ]

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )

    # ==================================
    # TASK-WISE PERFORMANCE HISTORY
    # ==================================

    st.subheader("Task-wise Performance History")

    st.dataframe(
        records,
        use_container_width=True,
        hide_index=True
    )

    # ==================================
    # DOWNLOAD CSV
    # ==================================

    st.download_button(
        "⬇️ Download Performance Results (CSV)",
        data=records_to_csv(records),
        file_name="streamlit_performance_results.csv",
        mime="text/csv"
    )


# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("System Information")

    st.write("**Model:** Llama 3.2 (3B)")

    st.write("**Framework:** LangChain")

    st.write("**Workflow:** LangGraph")

    st.write("**Interface:** Streamlit")

    st.write("**Verification Methods:**")

    st.write("- Oracle Verification")

    st.write("- Metamorphic Testing")

    st.write("- Feedback-based Retry")

    st.divider()

    if st.button("Clear Conversation"):

        st.session_state.messages = []

        st.rerun()

    if st.button("Clear Performance Records"):

        st.session_state.performance_records = []

        st.rerun()
