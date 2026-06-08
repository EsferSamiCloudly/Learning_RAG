from langchain_groq import ChatGroq
from config import settings
llm= ChatGroq(api_key=settings.GROQ_API_KEY,model=settings.GROQ_MODEL, temperature=0.7,)
