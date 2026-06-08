from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.graph import END, START, StateGraph
from typing_extensions import TypedDict

from groq_client import llm


class ChatState(TypedDict):
    messages: list
    response: str


SYSTEM_PROMPT = """You are a helpful educational assistant. The user has uploaded a document and is asking questions about it.

STRICT RULES:
- Answer ONLY from the provided document context. Do not use outside knowledge.
- If the context contains the answer, give it directly and precisely.
- If the context mentions a lecture number (e.g. "Lecture 15"), use that to infer the total count.
- Never say "the context does not provide" if the answer can be reasonably inferred from what is given.
- Do not add disclaimers or say the document may have more content — trust the context fully.
- Keep answers concise and direct."""


def llm_node(state: ChatState) -> ChatState:
    messages = [SystemMessage(content=SYSTEM_PROMPT)] + state["messages"]
    response = llm.invoke(messages)
    return {"messages": state["messages"], "response": response.content}


def build_chat_graph():
    graph=StateGraph(ChatState)
    graph.add_node("llm", llm_node)
    graph.add_edge(START, "llm")
    graph.add_edge("llm", END)
    return graph.compile()

chat_graph = build_chat_graph()

