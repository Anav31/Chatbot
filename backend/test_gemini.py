import google.generativeai as genai
import os

from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

print("API KEY:", api_key)

genai.configure(api_key=api_key)

models = genai.list_models()

print("\nAVAILABLE MODELS:\n")

for model in models:
    print(model.name)