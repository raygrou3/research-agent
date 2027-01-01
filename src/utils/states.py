from typing_extensions import TypedDict, NotRequired, Annotated
from langgraph.graph import MessagesState
from typing import Optional, List, Literal
from src.utils.objects import Analyst
import operator


#State used only for creating_analysts graph
class GenerateAnalystsState(TypedDict):
    topic: str # research topic
    max_analysts: int # Number of analysts
    human_analyst_feedback: NotRequired[Optional[str]] # Feedback of human for what is generated
    analysts: NotRequired[List[Analyst]] # List of all analysts

#state for subgraph execution
class InterviewState(MessagesState):
    max_num_turns: int # NUmber of turns of conversations
    data_source: Literal["web","file","hybrid"]
    file_data:NotRequired[Optional[str]]
    rag_store_id:str
    context: Annotated[list,operator.add] #source of documentations
    analyst: Analyst #analysts
    interview: str #transcript
    sections: list #

#state for main graph execution
class ResearchGraphState(TypedDict):
    topic: str # research topic
    max_analysts: int # Number of analysts
    data_source: Literal["web","file","hybrid"] #type of data source
    file_data: NotRequired[Optional[str]]
    rag_store_id:str
    human_analyst_feedback: NotRequired[Optional[str]] # Feedback of human for what is generated
    analysts: NotRequired[List[Analyst]] # List of all analysts
    sections: Annotated[list,operator.add]
    introduction: str
    content: str #for final report
    conclusion: str
    final_report:str