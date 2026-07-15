import requests

response = requests.post(
    "http://localhost:11434/api/generate",
    json={
        "model": "phi3:mini",
        "prompt": "What is Artificial Intelligence?",
        "stream": False
    }
)

print(response.json()["response"])