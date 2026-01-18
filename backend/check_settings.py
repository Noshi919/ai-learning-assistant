from app.config import settings
print(f"Gemini API Key: {settings.gemini_api_key[:10] if settings.gemini_api_key else 'None'}...")
print(f"OpenAI API Key: {settings.openai_api_key[:10] if settings.openai_api_key else 'None'}...")
print(f"Supabase URL: {settings.supabase_url}")
print(f"Supabase Key: {settings.supabase_key[:10] if settings.supabase_key else 'None'}...")
