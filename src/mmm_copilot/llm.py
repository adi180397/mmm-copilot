import os
from dotenv import load_dotenv
load_dotenv()

from langchain_groq import ChatGroq

load_dotenv()

DEFAULT_MODEL = "llama-3.3-70b-versatile"


def get_llm(temperature: float = 0.0) -> ChatGroq:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("Set GROQ_API_KEY in .env")
    return ChatGroq(
        model=os.getenv("LLM_MODEL", DEFAULT_MODEL),
        temperature=temperature,
        api_key=api_key,
    )