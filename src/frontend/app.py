from uuid import uuid4
import hashlib
import tempfile
from pathlib import Path
import streamlit as st
from langgraph.types import Command
from src.agent import graph
from src.utils.objects import Analyst, Perspectives
from src.utils.config import MAX_ANALYSTS
from src.utils.RAG import index_pdf

def show_analysts(analysts: Perspectives):
    """function to show analysts in formatted form"""
    for index, analyst in enumerate(analysts,start=1):
        if isinstance(analyst,Analyst):
            details=analyst.model_dump()
        else:
            details=analyst
        name=details.get("name")
        with st.expander(name,expanded=True):
            st.markdown(f"**Role** {details.get('role')}")
            st.markdown(f"**Affiliation** {details.get('affiliation')}")
            st.markdown(f"**Description** {details.get('description')}")


st.title("Research Agent")

st.markdown("#### Select data source")
if "data_source" not in st.session_state:
    st.session_state.data_source = None

left,middle,right = st.columns(3)

if left.button("Web", width="stretch", key="web"):
    st.session_state.data_source = "web"

if middle.button("Upload Document", width="stretch", key="upload"):
    st.session_state.data_source = "upload"

if right.button("Hybrid", width="stretch", key="hybrid"):
    st.session_state.data_source = "hybrid"

file = None
pdf_path = None
rag_store_id = st.session_state.get("rag_store_id")

if st.session_state.get("data_source") in ["upload", "hybrid"]:
    file = st.file_uploader(
        label="Uploaded PDF File",
        type=["pdf"],
        key="uploaded_file",
    )

    if file is not None:
        file_bytes = file.getvalue()
        file_fingerprint = hashlib.sha256(file_bytes).hexdigest()

        if st.session_state.get("uploaded_file_fingerprint") != file_fingerprint:
            rag_store_id = str(uuid4())
            st.session_state["rag_store_id"] = rag_store_id
            st.session_state["uploaded_file_fingerprint"] = file_fingerprint
            st.session_state.pop("indexed_rag_key", None)
        elif rag_store_id is None:
            rag_store_id = str(uuid4())
            st.session_state["rag_store_id"] = rag_store_id

        temp_dir = Path(tempfile.gettempdir()) / "langraph_uploads" / rag_store_id
        temp_dir.mkdir(parents=True, exist_ok=True)
        pdf_path = temp_dir / file.name
        pdf_path.write_bytes(file_bytes)
        st.session_state["pdf_path"] = str(pdf_path)

        st.write("FILE:", file.name)
        st.write("TYPE:", file.type)


with st.form("user_input"):
    topic=st.text_input("What topic do you want to research?",key="topic")
    max_analysts=st.slider(
        label="How many analysts should be created?",
        min_value=1,
        max_value=MAX_ANALYSTS,
        value=1,
        key="max_analysts"
    )

    generate=st.form_submit_button(
        label="Generate analyst(s)",
        type="primary"
    )

if generate:
    if not topic.strip():
        st.error("Enter a topic before generating analysts.")
    elif st.session_state.get("data_source") in ["upload", "hybrid"] and file is None:
        st.error("Upload a PDF before generating analysts.")
    else:
        thread_id=str(uuid4())
        data_source = {
            "web": "web",
            "upload": "file",
            "hybrid": "hybrid",
        }.get(st.session_state.get("data_source"), "web")
        graph_input = {
            "topic": topic.strip(),
            "max_analysts": max_analysts,
            "data_source": data_source,
        }

        if data_source in ["file", "hybrid"]:
            rag_store_id = st.session_state["rag_store_id"]
            file_fingerprint = st.session_state["uploaded_file_fingerprint"]
            pdf_path = Path(st.session_state["pdf_path"])

            try:
                indexed_rag_key = f"{rag_store_id}:{file_fingerprint}"
                if st.session_state.get("indexed_rag_key") != indexed_rag_key:
                    index_pdf(pdf_path, rag_store_id)
                    st.session_state["indexed_rag_key"] = indexed_rag_key
            except Exception as exc:
                st.error(f"Could not index uploaded PDF: {exc}")
                st.stop()

            graph_input["rag_store_id"] = rag_store_id
            graph_input["file_data"] = str(pdf_path)

        result = graph.invoke(
            graph_input,
            config={
                "configurable":{
                    "thread_id":thread_id
                }
            }
        )
        st.session_state["analyst_thread_id"]=thread_id    
        st.session_state["analyst_result"]=result
        st.rerun()
        
result=st.session_state.get("analyst_result")
# print(result)

if result is not None:
    st.subheader("Generated Analysts")
    show_analysts(result.get("analysts",[]))

    if result.get("__interrupt__"):
        st.caption("review the analysts, then approve them or provide feedback to regenerate.")
        with st.form("analyst_review"):
            feedback=st.text_area(label="Feedback for regeneration.")
            approve=st.form_submit_button("Approve")
            regenerate=st.form_submit_button("Regenerate", type="primary")

        if approve or regenerate:
            if regenerate and feedback.strip()=="":
                st.error("Enter feedback before regenerating analysts")
            else:
                if approve:
                    resume_value="continue"
                else:
                    resume_value=feedback.strip()
                with st.spinner("Continuing the research workflow..."):
                    result=graph.invoke(
                        Command(resume=resume_value),
                        config={
                            "configurable":{
                                "thread_id":st.session_state.get("analyst_thread_id")
                            }
                        }
                    )
                st.session_state["analyst_result"]=result
                st.rerun()
    else:
        final_report=result.get("final_report")
        if final_report:
            st.subheader("Research report")
            st.markdown(final_report)
        else:
            st.error("The graph completed without producing a final report.")