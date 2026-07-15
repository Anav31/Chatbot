import os
import json


class KBLoader:

    def __init__(self, kb_path: str):

        self.kb_path = kb_path

    def load_all_kb(self):

        """
        Dynamically loads all JSON KB files recursively.
        """

        all_documents = []

        for root, dirs, files in os.walk(self.kb_path):

            for file in files:

                if file.endswith(".json"):

                    full_path = os.path.join(root, file)

                    try:

                        with open(full_path, "r", encoding="utf-8") as f:

                            data = json.load(f)

                            # CASE 1 → DIRECT LIST
                            if isinstance(data, list):

                                all_documents.extend(data)

                            # CASE 2 → DICT WITH "data"
                            elif isinstance(data, dict):

                                if "data" in data and isinstance(data["data"], list):

                                    all_documents.extend(data["data"])

                                else:
                                    print(f"Skipping invalid dict format: {file}")

                            else:

                                print(f"Skipping unsupported format: {file}")

                    except Exception as e:

                        print(f"Error loading {file}: {e}")

        print(f"\nTotal Loaded Documents: {len(all_documents)}")

        return all_documents