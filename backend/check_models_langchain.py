from langchain_google_genai import ChatGoogleGenerativeAI
from app.config import settings
import asyncio
import os

# Set environment variable for encoding
os.environ["PYTHONIOENCODING"] = "utf-8"

def check():
    if not settings.gemini_api_key:
        print("GEMINI_API_KEY not found")
        return
    
    # Try different model names
    models = ["gemini-1.5-flash", "gemini-flash-latest", "gemini-2.0-flash", "gemini-pro-latest"]
    
    for model_name in models:
        print(f"Testing {model_name}...")
        try:
            llm = ChatGoogleGenerativeAI(model=model_name, google_api_key=settings.gemini_api_key)
            response = llm.invoke("hi")
            print(f"SUCCESS: {model_name} works! Content: {response.content[:50]}...")
            return
        except Exception as e:
            print(f"FAILED: {model_name}: {e}")

if __name__ == "__main__":
    check()
