import streamlit as st
from langgraph_backend import chatbot,retrieve_all_threads
from langchain_core.messages import AIMessageChunk, HumanMessage
import uuid # to generate the new thread ID everytime

# ********************UTILITY FUNCTION*********************************
def generate_thread_id():
    thread_id = uuid.uuid4()
    return thread_id

def reset_chat():
    thread_id = generate_thread_id()
    st.session_state["thread_id"] = thread_id
    add_thread(st.session_state["thread_id"])
    st.session_state["message_history"] = []

def add_thread(thread_id):
    if thread_id not in st.session_state["chat_threads"]:
        st.session_state["chat_threads"].append(thread_id)

def load_conversation(thread_id):
    state = chatbot.get_state(config={"configurable": {"thread_id": str(thread_id)}})
    return state.values.get("messages", [])


# ********************SESSION SETUP*********************************

if "message_history" not in st.session_state:
    st.session_state["message_history"] = []

if "thread_id" not in st.session_state:
    st.session_state["thread_id"] = generate_thread_id()

if "chat_threads" not in st.session_state:
    st.session_state["chat_threads"] = retrieve_all_threads()

add_thread(st.session_state["thread_id"])  # Register current thread ID


# ********************SIDEBAR UI*********************************
st.sidebar.title("LangGraph ChatBot")

if st.sidebar.button("New Chat"):
    reset_chat()

st.sidebar.header("My Conversations")

for thread_id in st.session_state["chat_threads"]:
    if st.sidebar.button(str(thread_id)):
        st.session_state["thread_id"] = thread_id
        messages = load_conversation(thread_id)

        temp_messages = []
        for message in messages:
            role = "user" if isinstance(message, HumanMessage) else "assistant"

            if isinstance(message.content, list):
                text_content = "".join(
                    block.get("text", "") for block in message.content if isinstance(block, dict)
                )
            else:
                text_content = message.content

            temp_messages.append({"role": role, "content": text_content})

        st.session_state["message_history"] = temp_messages

#****************************MAIN UI*******************************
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
    
    #CONFIG ={"configurable": {"thread_id": str(st.session_state["thread_id"])}}
    #replace above config with another config in a way that it create threads in langsmith dashboard as in 
    # UI of the chatbot so the chats of different threads remain seperate

    CONFIG={
        "configurable": {"thread_id": str(st.session_state["thread_id"])},
        "metadata":{"thread_id": str(st.session_state["thread_id"])},
        "run_name":"chat_turn"
    }
    def generate_chunks():
        for message_chunk, metadata in chatbot.stream(
            {"messages": [HumanMessage(content=user_input)]},
            config=CONFIG,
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
