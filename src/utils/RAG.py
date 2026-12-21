from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document
from uuid import uuid4

from pathlib import Path
from typing import List
from pypdf import PdfReader

from dotenv import load_dotenv
load_dotenv()

def read_pdf_text(pdf_path: str | Path) -> str:
    """read the text from the pdf"""

    path=Path(pdf_path)
    if not path.exists():
        raise FileNotFoundError

    reader=PdfReader(str(path))
    text_parts=[page.extract_text() or "" for page in reader.pages]
    return "\n".join(text_parts)


def read_multiple_pdf(pdf_paths:List[str|Path])->List[Document]:
    docs=[]
    for path in pdf_paths:
        path_obj=Path(path)
        text=read_pdf_text(path_obj)
        docs.append(Document(page_content=text, metadata={"source":str(path_obj)}))
    return docs

doc_paths=[
    "sample/path/test.pdf"
]

# print(read_multiple_pdf(doc_paths))

embeddings=GoogleGenerativeAIEmbeddings(model="gemini-embedding-001")
vector_store=InMemoryVectorStore(embeddings)

# docs=read_multiple_pdf(doc_paths)
# text_splitter=RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
# all_splits=text_splitter.split_documents(docs)

# print(f"split documentations into {len(all_splits)} chunks")

# vector_store.add_documents(documents=all_splits)

# print(f"indexed {len(all_splits)} chunks")


_RAG_STORES = {}

def index_pdf(pdf_path: str | Path, rag_store_id: str) -> str:
    docs = read_multiple_pdf([pdf_path])
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    splits = splitter.split_documents(docs)

    # Embeddings should not be recreated if unnecessary.
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001"
    )
    vector_store = InMemoryVectorStore(embeddings)

    for doc in splits:
        doc.metadata["rag_store_id"] = rag_store_id

    vector_store.add_documents(splits)
    _RAG_STORES[rag_store_id] = vector_store
    return rag_store_id


def search_document(query: str, rag_store_id: str) -> str:
    store = _RAG_STORES.get(rag_store_id)
    if store is None:
        raise ValueError(
            f"No RAG store found for rag_store_id={rag_store_id}"
        )

    retrieved_docs = store.similarity_search(query, k=4)

    if not retrieved_docs:
        return ""

    formatted_docs = []
    for doc in retrieved_docs:
        source = doc.metadata.get("source", "uploaded.pdf")
        formatted_docs.append(
            "<Document "
            f'source="{source}" '
            f'rag_store_id="{rag_store_id}">\n'
            f"{doc.page_content}\n"
            "</Document>"
        )

    return "\n\n".join(formatted_docs)
