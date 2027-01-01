from dotenv import load_dotenv
from src.utils.states import GenerateAnalystsState, InterviewState, ResearchGraphState
from src.utils.models import llm
from src.utils.objects import Analyst, Perspectives, SearchQuery, HumanFeedback
from src.utils.prompts import (
    analyst_instruction, 
    human_feedback_parser,
    question_instructions, 
    search_instructions, 
    answer_instructions, 
    section_writer_instructions,
    intro_conclusion_instructions,
    report_writer_instructions
    )
from src.utils.RAG import search_document
from src.utils.config import MAX_ANALYSTS
from langchain.messages import SystemMessage, HumanMessage
from langchain_core.messages import get_buffer_string
from langchain_tavily import TavilySearch
from langgraph.types import interrupt

load_dotenv()

def create_analysts(state: GenerateAnalystsState):
    """
    Create Analysts
    """
    topic=state.get("topic")
    max_analysts=state.get("max_analysts")
    if not max_analysts:
        max_analysts=0
    human_analyst_feedback=state.get("human_analyst_feedback","")
    while (max_analysts<=0 or max_analysts>MAX_ANALYSTS):
        feedback=interrupt({
            "instructions":f"The provided number of analysts is not allowed. Please provide a positive count, less than or equal to {MAX_ANALYSTS}"
        })
        try:
            analyst_count=int(feedback)
        except(TypeError, ValueError):
            continue
        max_analysts=analyst_count

    #enforce structured ouytput
    structured_llm=llm.with_structured_output(Perspectives)

    #system message
    system_message= analyst_instruction.format(
                            topic=topic,
                            human_analyst_feedback=human_analyst_feedback,
                            max_analysts=max_analysts
                        )

    #generate analysts
    analysts=structured_llm.invoke([SystemMessage(content=system_message)]+[HumanMessage(content="Please generate the set of analysts")])

    return {
        "analysts":analysts.analysts[:MAX_ANALYSTS], 
        "max_analysts":max_analysts
    }

def human_feedback(state: GenerateAnalystsState):
    """
    This is where the human gives the feedback about the analysts given

    """
    feedback=interrupt({
        "question":"Are these analysts okay for you?",
        "analysts":[
            i.model_dump() if hasattr(i,"model_dump") else i 
            for i in state.get("analysts",[])
        ],
        "instructions":"Return feedback to regenerate analysts or return empty/perfect/continue/okay to approve and continue the graph"
    })

    structured_llm=llm.with_structured_output(HumanFeedback)

    if feedback is None:
        return {"human_analyst_feedback":None}

    if isinstance(feedback,str):
        feedback=feedback.strip()
        system_message=human_feedback_parser.format(feedback=feedback)

        if feedback=="":
            return {"human_analyst_feedback":None}
        if feedback.lower() in {"perfect","continue","yes","okay"}:
            return {"human_analyst_feedback":None}

        parsed=structured_llm.invoke([SystemMessage(content=system_message)]+[HumanMessage(content="Parse the given feedback")])
        #strip to handle whitespace
        if parsed.topic is not None and parsed.topic.strip() !="" :
            topic=parsed.topic.strip()
        else:
            topic=state.get("topic")
        if parsed.max_analysts is not None:
            max_analysts=parsed.max_analysts
        else:
            max_analysts=state.get("max_analysts")
        return {
            "human_analyst_feedback":feedback,
            "max_analysts":max_analysts,
            "topic":topic
        }
    return {"human_analyst_feedback":None}


def generate_question(state: InterviewState):
    """node to generate the questions"""

    analyst=state.get("analyst")
    if isinstance(analyst,dict):
        analyst=Analyst.model_validate(analyst)

    messages=state.get("messages")

    system_message=question_instructions.format(goals=analyst.persona)
    conversation = get_buffer_string(messages)
    question=llm.invoke(
        [SystemMessage(content=system_message), HumanMessage(content=conversation)]
    )

    return {"messages":[question]}

def search_web(state: InterviewState):
    """retrieve documents from web"""

    structured_llm=llm.with_structured_output(SearchQuery)

    search_instruction=SystemMessage(content=search_instructions)
    
    conversation = get_buffer_string(state["messages"])
    search_query=structured_llm.invoke(
        [search_instruction, HumanMessage(content=conversation)]
    )

    #search
    tavily_search=TavilySearch(max_results=2)
    data=tavily_search.invoke({"query":search_query.search_query})
    search_docs=data.get("results",data)

    formatted_search_docs="\n\n---\n\n".join(
        [
            f'<Document href="{doc["url"]}"/> \n {doc["content"]} \n</Document>'
            for doc in search_docs
        ]
    )

    return {"context":[formatted_search_docs]}


def search_web2(state: InterviewState):
    """retrieve documents from web"""

    structured_llm=llm.with_structured_output(SearchQuery)

    search_instruction=SystemMessage(content=search_instructions)
    
    conversation = get_buffer_string(state["messages"])
    search_query=structured_llm.invoke(
        [search_instruction, HumanMessage(content=conversation)]
    )

    #search
    tavily_search=TavilySearch(max_results=2)
    data=tavily_search.invoke({"query":search_query.search_query})
    search_docs=data.get("results",data)

    formatted_search_docs="\n\n---\n\n".join(
        [
            f'<Document href="{doc["url"]}"/> \n {doc["content"]} \n</Document>'
            for doc in search_docs
        ]
    )

    return {"context":[formatted_search_docs]}


def generate_answer(state: InterviewState):
    """Node to answer a question"""

    analyst=state.get("analyst")
    messages=state.get("messages")
    context=state.get("context")

    if isinstance(analyst,dict):
        analyst=Analyst.model_validate(analyst)

    system_message = answer_instructions.format(goals=analyst.persona, context=context)
    conversation = get_buffer_string(messages)
    answer=llm.invoke(
        [SystemMessage(content=system_message), HumanMessage(content=conversation)]
    )

    #name the o/p coming from llm to be called 'expert'
    answer.name="expert"

    #append to state
    return {"messages":[answer]}


def save_interview(state: InterviewState):
    "save interviews"
    messages=state.get("messages")
    interview=get_buffer_string(messages)
    return {"interview":interview}

def write_section(state: InterviewState):
    """
    Node to answer a question
    """

    interview=state.get("interview")
    context=state.get("context")
    analyst=state.get("analyst")

    if isinstance(analyst,dict):
        analyst=Analyst.model_validate(analyst)

    system_message=section_writer_instructions.format(focus=analyst.description)
    section=llm.invoke([SystemMessage(content=system_message)]+[HumanMessage(content=f"Use this source to write your section: {context}")])

    return {"sections":[section.text]}


def write_report(state: ResearchGraphState):
    sections=state.get("sections")
    topic=state.get("topic")

    formatted_str_sections="\n\n".join([f"{section}" for section in sections])
    system_message=report_writer_instructions.format(topic=topic, context=formatted_str_sections)
    report=llm.invoke([SystemMessage(content=system_message)]+[HumanMessage(content=f"Write a report based on these memos.")])
    return {"content":report.text}

def write_introduction(state: ResearchGraphState):
    sections=state.get("sections")
    topic=state.get("topic")
    formatted_str_sections="\n\n".join([f"{section}" for section in sections])

    # summarize sections into final report

    instructions = intro_conclusion_instructions.format(topic=topic, formatted_str_sections=formatted_str_sections)    
    intro = llm.invoke([instructions]+[HumanMessage(content=f"Write the report introduction")]) 
    return {"introduction": intro.text}

def write_conclusion(state: ResearchGraphState):
    sections = state["sections"]
    topic = state["topic"]
    formatted_str_sections = "\n\n".join([f"{section}" for section in sections])
    
    # Summarize the sections into a final report
    
    instructions = intro_conclusion_instructions.format(topic=topic, formatted_str_sections=formatted_str_sections)    
    conclusion = llm.invoke([instructions]+[HumanMessage(content=f"Write the report conclusion")]) 
    return {"conclusion": conclusion.text}

def finalize_report(state: ResearchGraphState):
    """ The is the "reduce" step where we gather all the sections, combine them, and reflect on them to write the intro/conclusion """
    # Save full final report
    content = state["content"]
    if content.startswith("## Insights"):
        content = content.strip("## Insights")
    if "## Sources" in content:
        try:
            content, sources = content.split("\n## Sources\n")
        except:
            sources = None
    else:
        sources = None

    final_report = state["introduction"] + "\n\n---\n\n" + content + "\n\n---\n\n" + state["conclusion"]
    if sources is not None:
        final_report += "\n\n## Sources\n" + sources
    return {"final_report": final_report}


def retrieve_document(state: InterviewState):
    rag_store_id = state.get("rag_store_id")

    if not rag_store_id:
        raise ValueError(
            "Uploaded-document source requires rag_store_id."
        )

    messages = state.get("messages", [])
    if not messages:
        raise ValueError("No conversation query available.")

    query = get_buffer_string(messages)
    formatted_context = search_document(query, rag_store_id)

    if not formatted_context:
        formatted_context = (
            "<Document source=\"uploaded.pdf\">\n"
            "No relevant text was retrieved from the uploaded document.\n"
            "</Document>"
        )

    return {"context": [formatted_context]}