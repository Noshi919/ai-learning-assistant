from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import SystemMessage, HumanMessage
import os
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY") or os.getenv("Gemini_API_KEY")

llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash",
    google_api_key=api_key,
    temperature=0
)

print("Test with SystemMessage only:")
try:
    response = llm.invoke([SystemMessage(content="Hello")])
    print(f"Success: {response.content}")
except Exception as e:
    print(f"Error as expected: {e}")

print("\nTest with SystemMessage + HumanMessage:")
try:
    response = llm.invoke([SystemMessage(content="Hello"), HumanMessage(content="Hi")])
    print(f"Success: {response.content}")
except Exception as e:
    print(f"Error: {e}")
