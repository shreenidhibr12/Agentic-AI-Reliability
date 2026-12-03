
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

    # Display user message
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

                        st.success("Oracle Verification Passed")

                    else:

                        st.error("Oracle Verification Failed")

                    st.write(
                        oracle.get("reason", "No reason provided.")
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
                # COMBINED VERIFICATION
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

                st.error("Task was rejected by the Analyzer.")

            else:

                st.error(
                    "Task could not be verified within the allowed attempts."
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

**Oracle Verification:** {oracle.get('passed', 'Unavailable')}

**Metamorphic Verification:** {metamorphic.get('passed', 'Unavailable')}
"""

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

        except Exception as e:

            st.error("An error occurred in the application.")

            st.exception(e)

            st.session_state.messages.append({
                "role": "assistant",
                "content": f"Application error: {str(e)}"
            })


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
