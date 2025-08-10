from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage
from langgraph.checkpoint.sqlite import SqliteSaver

from langgraph.graph.message import add_messages
from dotenv import load_dotenv

import sqlite3

from pydantic import BaseModel,Field,List

load_dotenv()

from langchain.chat_models import init_chat_model
from langchain.schema import HumanMessage, SystemMessage, AIMessage
llm = init_chat_model("google_genai:gemini-2.0-flash")

"*********************************** schema************************************"


class UserData(BaseModel):
    skill_level: str = Field(..., description="The skill level of the user, e.g., beginner, intermediate, advanced")
    previous_knowledge: list[str] = Field(..., description="A list of previous knowledge or topics the user is familiar with")
    type_of_intractions: str = Field(..., description="The type of interactions the user prefers, e.g., text, voice, video")



class ChatState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    userdata: Annotated[UserData, Field(description="Structured user data including skill level, previous knowledge, and type of interactions")]

"************************************nodes****************************"""
def chat_node(state: ChatState):
    messages = state['messages']
    response = llm.invoke(messages)
    return {"messages": [response]}


# create a node where llm ask a data fro the user using that if fills the state which is useed for fruther processing
def user_data_node(state: ChatState):
    messages = state["messages"]
    last_message = messages[-1].content if messages else ""

    # Prepare LLM with schema
    structured_llm = llm.with_structured_output(UserData)

    # Give clear extraction instructions
    prompt = f"""
    Extract the user's profile information from the text below.
    If something is missing, infer "unknown".
    Return a JSON object that matches this schema:
    skill_level: beginner | intermediate | advanced
    previous_knowledge: list of strings
    type_of_interactions: text | voice | video

    User text:
    {last_message}
    """

    # Call LLM and parse into UserData model
    user_data_response = structured_llm.invoke(prompt)

    return {
        "userdata": user_data_response,
        "messages": [HumanMessage(content="Got it — I’ve stored your learning profile!")]
    }








"***************************************** database setup ******************************"
connection = sqlite3.connect(database="chatbot.db",check_same_thread=False)

# Checkpointer
checkpointer = SqliteSaver(conn =connection )
"***************************************** graph setup ******************************"

graph = StateGraph(ChatState)
graph.add_node("chat", chat_node)
graph.add_node("get_user_data", user_data_node)

graph.set_entry_point("get_user_data")
graph.add_edge("get_user_data", "chat")

chatbot = graph.compile(checkpointer=checkpointer)
"********************************* utility functions ******************************"""
def get_database_threads():
    thread_set = set()
    for checkpoint in checkpointer.list(None):
        configurable = checkpoint.config.get("configurable", {})
        thread_id = configurable.get("thread_id",None)
        if thread_id:
            thread_set.add(thread_id)
    return list(thread_set) if thread_set else []


result = chatbot.invoke({"messages": [HumanMessage(content="Hello, how are you?")]}, config={'configurable': {'thread_id': 'thread_01'}} )

print(result)
