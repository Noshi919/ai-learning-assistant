import google.generativeai as genai
from dotenv import load_dotenv
import os

load_dotenv()
api_key = os.getenv("Gemini_API_KEY")

def test():
    model_name = "models/gemini-pro"
    print(f"Testing {model_name}...")
    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(model_name)
        res = model.generate_content("hi")
        print(f"Success: {res.text}")
    except Exception as e:
        print(f"Failed: {e}")

if __name__ == "__main__":
    test()
