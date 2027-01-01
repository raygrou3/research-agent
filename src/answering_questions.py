from src.utils.states import InterviewState
from src.utils.nodes import (
    generate_question,
    generate_answer,
    search_web,
    search_web2,
    save_interview,
    write_section,
    retrieve_document
)
from src.utils.edges import route_messages, route_research_source
from langgraph.graph import StateGraph, END, START
from langgraph.checkpoint.memory import InMemorySaver

builder=StateGraph(InterviewState)
builder.add_node("ask_question",generate_question)
builder.add_node("retrieve_document", retrieve_document)
builder.add_node("search_web",search_web)
builder.add_node("search_web2",search_web2)
builder.add_node("answer_question",generate_answer)
builder.add_node("save_interview",save_interview)
builder.add_node("write_section",write_section)

builder.add_edge(START, "ask_question")
builder.add_conditional_edges(
    "ask_question",
    route_research_source,
    ["search_web", "search_web2", "retrieve_document"],
)
builder.add_edge("retrieve_document", "answer_question")
# builder.add_edge("ask_question","search_web")
# builder.add_edge("ask_question","search_web2")
builder.add_edge("search_web2","answer_question")
builder.add_edge("search_web","answer_question")
builder.add_conditional_edges("answer_question",route_messages,['ask_question','save_interview'])
builder.add_edge("save_interview","write_section")
builder.add_edge("write_section",END)

interview_graph=builder.compile(checkpointer=InMemorySaver())