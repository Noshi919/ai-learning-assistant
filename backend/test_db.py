import asyncio
from app.database import db

async def test():
    try:
        print("Testing get_conversation_history...")
        history = await db.get_conversation_history("test-session")
        print(f"Success: {history}")
    except Exception as e:
        print(f"Caught error: {type(e).__name__}: {e}")

if __name__ == "__main__":
    asyncio.run(test())
