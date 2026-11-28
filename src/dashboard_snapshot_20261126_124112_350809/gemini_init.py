from google import genai
from flagpilot_runtime import userdata

gemini_key = userdata.get("GEMINI_API_KEY")

ai_client = genai.Client(api_key=gemini_key)

print("Gemini AI client initialized!")

print("\nAvailable Flash models:")

for model in ai_client.models.list():
    if "flash" in model.name.lower():
        print(model.name)