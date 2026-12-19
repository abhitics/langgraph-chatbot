import streamlit as st
from langgraph_backend import chatbot
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage 

#message_history=[]
# rather than using simple message_hitory dict use streamlit's built in dict session_state because as 
# you press ENTER message history would reset so its useless ,Hence use session_state that reset when page
# is refreshed

if 'message_history' not in st.session_state:
    st.session_state['message_history']=[]

#loading conversation history 
for message in st.session_state['message_history']:
    with st.chat_message(message['role']):
        st.text(message['content'])

user_input=st.chat_input("Type Here: ") 

if user_input:
    #first add message to message history
    st.session_state['message_history'].append({"role":"User","content":user_input})
    with st.chat_message("user"):
        st.text(user_input)

if user_input:
    #first add message to message history
    config = {"configurable": {"thread_id": "1"}}
    response = chatbot.invoke(
        {"messages": [HumanMessage(content=user_input)]}, config=config
    )    
    raw_content=response['messages'][-1].content
    if isinstance(raw_content, list):
        ai_message = "".join(
            block.get("text", "")
            for block in raw_content
            if isinstance(block, dict)
        )
    else:
        ai_message = raw_content
    st.session_state['message_history'].append({"role":"assistant","content":ai_message})
    with st.chat_message("assistant"):
        st.text(ai_message)
 
