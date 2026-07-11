from langgraph.graph import StateGraph, START, END
from typing import TypedDict, Annotated
from langchain_core.messages import BaseMessage, HumanMessage
from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.graph.message import add_messages
import sqlite3


load_dotenv()

## If you have openAI API key and want to use OpenAI models, uncomment the line below and comment the Gemini LLM initialization

# llm = ChatOpenAI()

## if you want to use Gemini LLM 
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash",
    temperature=0.7
)


class ChatState(TypedDict):

    messages: Annotated[list[BaseMessage], add_messages]
    title: str


def content_to_text(content):
    if isinstance(content, list):
        return "".join(
            item.get("text", "") if isinstance(item, dict) else str(item)
            for item in content
        ).strip()

    return str(content).strip()



def chat_node(state: ChatState):
    #take user query from state
    messages = state['messages']
    title = state.get('title', '').strip()

    # Create the title only once from the first user prompt
    if not title and len(messages) == 1 and isinstance(messages[0], HumanMessage):
        title_prompt = f"""
        Create a short chat title in 4 to 6 words.
        Base it only on this first user prompt:

        {messages[0].content}

        Return only the title.
        """

        title_response = llm.invoke(title_prompt)
        title = content_to_text(title_response.content)

        if title.startswith('#'):
            title = title.lstrip('#').strip()

        title = title.strip('"').strip("'").strip()

    # send to llm
    response = llm.invoke(messages)
    print("LLM Response:", response.content)
    # response store state
    return {'messages': [response], 'title': title or 'New Chat'}


conn = sqlite3.connect(database="chatbot.db", check_same_thread=False)
checkpoint = SqliteSaver(conn)

graph = StateGraph(ChatState)

# add nodes
graph.add_node('chat_node', chat_node)

#add edges
graph.add_edge(START, 'chat_node')
graph.add_edge('chat_node', END)


chatbot = graph.compile(checkpointer=checkpoint)


def get_all_threads():
    all_threads = set()
    for ckpt in checkpoint.list(None):
        all_threads.add(ckpt.config['configurable']['thread_id'])

    return list(all_threads)