import streamlit as st
from backend_langgraph import chatbot
from langchain_core.messages import AIMessageChunk, HumanMessage

if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

# Loading conversation history
for message in st.session_state["message_history"]:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

user_input = st.chat_input("Type Here: ")

if user_input:
    # 1. Add user message to message history and display
    st.session_state["message_history"].append(
        {"role": "user", "content": user_input}
    )
    with st.chat_message("user"):
        st.markdown(user_input)

    # 2. Define a proper generator function for streaming
    def generate_chunks():
        for message_chunk, metadata in chatbot.stream(
            {"messages": [HumanMessage(content=user_input)]},
            config={"configurable": {"thread_id": "thread-1"}},
            stream_mode="messages",
        ):
            if isinstance(message_chunk, AIMessageChunk):
                content = message_chunk.content
                if isinstance(content, list):
                    for block in content:
                        if isinstance(block, dict) and "text" in block:
                            yield block["text"]
                elif isinstance(content, str):
                    yield content

    # 3. Stream response and save to history
    with st.chat_message("assistant"):
        ai_message = st.write_stream(generate_chunks())

    st.session_state["message_history"].append(
        {"role": "assistant", "content": ai_message}
    )
