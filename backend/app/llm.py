from langchain_openai import ChatOpenAI
from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings

def get_llm(temperature=0.7):
    """
    Get the appropriate LLM based on available API keys.
    Prioritizes OpenAI if both are available.
    """
    if settings.demo_mode:
        return None  # Always use demo mode if enabled
    if settings.openai_api_key:
        return ChatOpenAI(
            model="gpt-4",
            temperature=temperature,
            api_key=settings.openai_api_key
        )
    if settings.gemini_api_key:
        return ChatGoogleGenerativeAI(
            model="gemini-2.0-flash",
            temperature=temperature,
            google_api_key=settings.gemini_api_key,
            max_retries=3
        )
    # Fallback to error if no keys and not demo mode
    return ChatOpenAI(
        model="gpt-4",
        temperature=temperature
    )
