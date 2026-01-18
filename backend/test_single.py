from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("Gemini_API_KEY")

def test():
    model = "gemini-2.0-flash"
    print(f"Testing {model}...")
    try:
        llm = ChatGoogleGenerativeAI(model=model, google_api_key=api_key)
        res = llm.invoke("hi")
        print(f"Success: {res.content}")
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    test()
