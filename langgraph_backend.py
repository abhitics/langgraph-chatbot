from langgraph.graph import StateGraph,START,END
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Annotated,TypedDict
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage # all messages inherit from BASEMESSAGE
from dotenv import load_dotenv,find_dotenv
from langgraph.graph.message import add_messages #add_messages is a built-in reducer function in LangGraph
from langgraph.checkpoint.sqlite import SqliteSaver 
import sqlite3

load_dotenv(find_dotenv(),override=True)

llm=ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite")

class ChatBotState(TypedDict):
    messages:Annotated[list[BaseMessage],add_messages]   #it can store any kind of MESSAGE 

def chat_node(state:ChatBotState):
    #take user query from state
    messages=state["messages"]

    # send to llm
    response=llm.invoke(messages)

    #response store state
    return {"messages":[response]}

connection=sqlite3.connect(database="chatbot.db",check_same_thread=False)

checkpointer=SqliteSaver(conn=connection)

graph=StateGraph(ChatBotState)

graph.add_node("chat_node",chat_node)

graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)

chatbot=graph.compile(checkpointer=checkpointer)

def retrieve_all_threads():
    all_threads=set()

    for checkpoint in checkpointer.list(None):
        all_threads.add(checkpoint.config['configurable']['thread_id'])
    return list(all_threads)



