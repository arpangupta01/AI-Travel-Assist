from langchain_groq import ChatGroq
from dotenv import load_dotenv
load_dotenv()
import os
class LLM:
    def __init__(self):
        pass
    
    def get_llm(self):
        GROQ_API_KEY = os.getenv("GROQ_API_KEY")
        print(f"grok api key {GROQ_API_KEY}")
        llm = ChatGroq(model="openai/gpt-oss-120b", api_key=GROQ_API_KEY, temperature=0.2)
        return llm