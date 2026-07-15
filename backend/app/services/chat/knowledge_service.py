import json


class KnowledgeService:

    @staticmethod
    def load_knowledge_base():

        with open(
            "app/knowledge_base/data.json",
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)