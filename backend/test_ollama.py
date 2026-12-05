from app.services.llm.ollama_service import OllamaService


if __name__ == "__main__":

    response = OllamaService.generate_response(
        "What is Artificial Intelligence?"
    )

    if not response:
        raise RuntimeError("Ollama inference failed.")

    print("Model:", OllamaService.MODEL_NAME)
    print("API URL:", OllamaService.API_URL)
    print("Inference successful: True")
    print("Response:", response)