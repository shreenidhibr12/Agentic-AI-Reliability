
import streamlit as st
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, AIMessage

st.set_page_config(page_title="LLM Agent Chat")

st.title("LLM Agent Chat")
st.caption("Chat with your locally running AI agent")

# Connect to Llama model
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)

# Store conversation history
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display previous messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# User input
if prompt := st.chat_input("Type your message..."):

    # Display and store user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt
    })

    with st.chat_message("user"):
        st.markdown(prompt)

    # Convert history into LangChain message format
    chat_history = []

    for message in st.session_state.messages:
        if message["role"] == "user":
            chat_history.append(
                HumanMessage(content=message["content"])
            )
        else:
            chat_history.append(
                AIMessage(content=message["content"])
            )

    # Generate response
    with st.chat_message("assistant"):
        with st.spinner("Agent is thinking..."):
            try:
                response = llm.invoke(chat_history)
                answer = response.content

                st.markdown(answer)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:
                st.error(f"Error: {e}")
