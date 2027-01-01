## Research Agent
A Streamlit application that uses LangGraph and Google Gemini to generate research analysts, conduct source-based(Web or RAG based) interviews, and assemble a final report.

### Features
- Generate multiple analyst personas for a research topic
- Choose between web research, uploaded PDFs, or hybrid sources(WIP)
- Review generated analysts before continuing
- Request analyst regeneration using human feedback
- Generate an interview-based research report
- Index uploaded PDF content using Gemini embeddings and in-memory RAG
- Track workflow progress for the Streamlit interface

### Requirements
- Python 3.14
- A Google Gemini API key
- A Tavily API key for web research
- uv or another Python package manager

### Environment File

``` env
GEMINI_API_KEY=your_gemini_api_key
TAVILY_API_KEY=your_tavily_api_key
MAX_ANALYSTS=3
```
#### and optionally the langsmith keys
``` env
LANGSMITH_API_KEY=your_langsmith_api_key
LANGSMITH_TRACING=true
LANGSMITH_ENDPOINT=https://api.smith.langchain.com
LANGSMITH_PROJECT=your_project_name
```

### Running the App
``` bash
python -m streamlit run .\src\frontend\app.py
```
