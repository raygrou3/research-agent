from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv

load_dotenv()  # Load environment variables from .env file

llm=ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite",temperature=0)
