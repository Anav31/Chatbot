from app.services.llm.ollama_service import (
    OllamaService
)

response = (
    OllamaService
    .generate_response(
        "What is AI?"
    )
)

print(response)