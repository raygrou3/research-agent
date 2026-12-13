from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_core.documents import Document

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

docs=read_multiple_pdf(doc_paths)
text_splitter=RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
all_splits=text_splitter.split_documents(docs)

print(f"split documentations into {len(all_splits)} chunks")

vector_store.add_documents(documents=all_splits)

print(f"indexed {len(all_splits)} chunks")
