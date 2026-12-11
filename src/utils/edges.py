from dotenv import load_dotenv
from langgraph.graph import END
from langchain.messages import AIMessage, HumanMessage
from src.utils.states import GenerateAnalystsState, InterviewState, ResearchGraphState
from langgraph.types import Send

from typing import Literal
load_dotenv()

def should_continue(state:GenerateAnalystsState)->Literal["create_analysts",END]:
    """Return the next node to execute"""

    human_analyst_feedback=state.get("human_analyst_feedback",None)

    if human_analyst_feedback is not None:
        return "create_analysts"

    return END


def route_messages(state: InterviewState, name: str = "expert"):
    """
    route between question and answer
    """

    messages=state.get("messages")
    max_num_turns=state.get("max_num_turns",2)

    #check the number of expert answers
    num_responses=len([m for m in messages if isinstance(m, AIMessage) and m.name==name])
    if num_responses>=max_num_turns:
        return "save_interview"
    
    return "ask_question"

def intiate_all_interviews(state: ResearchGraphState):
    """THis is the map step where we run each interview in subgraph using send API"""
    human_analyst_feedback=state.get("human_analyst_feedback")

    if human_analyst_feedback:
        return "create_analysts"
    else:
        topic=state.get("topic")
        return[
            Send("conduct_interview",{
                "analyst":analyst,
                "messages":[HumanMessage(content=f"so you said you were writing an article on the topic {topic}")]
            }) for analyst in state.get("analysts")
        ]