from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("Gemini_API_KEY")

def test_model(model_name):
    print(f"Testing model: {model_name}")
    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0
    )

    messages = [
        SystemMessage(content="You are a helpful assistant."),
        HumanMessage(content="Hello")
    ]

    try:
        response = llm.invoke(messages)
        print(f"Success! Response: {response.content[:50]}...")
        return True
    except Exception as e:
        print(f"Error for {model_name}: {e}")
        return False

# Try common aliases
test_model("gemini-1.5-flash")
test_model("gemini-flash-latest")
test_model("gemini-1.5-pro")
