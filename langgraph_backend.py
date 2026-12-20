from langgraph.graph import StateGraph,START,END
from langchain_google_genai import ChatGoogleGenerativeAI
from typing import Annotated,TypedDict
from langchain_core.messages import BaseMessage,HumanMessage,AIMessage # all messages inherit from BASEMESSAGE
from dotenv import load_dotenv,find_dotenv
from langgraph.graph.message import add_messages #add_messages is a built-in reducer function in LangGraph
from langgraph.checkpoint.memory import InMemorySaver #  store data in RAM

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

checkpointer=InMemorySaver() #Creates an in-memory storage backend to save the graph's state (chat history) between 
# turns. (Note: This clears when the script restarts)
graph=StateGraph(ChatBotState)

graph.add_node("chat_node",chat_node)

graph.add_edge(START,"chat_node")
graph.add_edge("chat_node",END)

chatbot=graph.compile(checkpointer=checkpointer)

thread_id='1' #Sets a unique session ID so the checkpointer knows which conversation history to load and update





