import requests


class OllamaService:

    MODEL_NAME = "phi3:mini"

    @staticmethod
    def generate_response(
        prompt: str
    ):

        try:

            response = requests.post(

                "http://localhost:11434/api/generate",

                json={

                    "model":
                        OllamaService.MODEL_NAME,

                    "prompt":
                        prompt,

                    "stream":
                        False
                },

                timeout=120
            )

            response.raise_for_status()

            return (

                response.json()
                .get(
                    "response",
                    ""
                )
                .strip()
            )

        except Exception as e:

            return (
                f"LLM Error: {str(e)}"
            )