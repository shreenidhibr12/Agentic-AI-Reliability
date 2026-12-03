
from langchain_ollama import ChatOllama

# Connect to the local Llama model
llm = ChatOllama(
    model="llama3.2:3b",
    temperature=0
)

# Send a question to the model
response = llm.invoke(
    "Explain what an AI agent is in simple words."
)

# Display the response
print(response.content)
