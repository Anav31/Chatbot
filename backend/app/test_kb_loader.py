from app.services.kb_loader import KBLoader
from app.core.config.settings import settings
loader = KBLoader(str(settings.KB_PATH))

documents = loader.load_all_kb()

print(f"\nTotal KB Documents Loaded: {len(documents)}")

if documents:

    print("\nSample Document:\n")

    print(documents[0])

else:

    print("\nNo documents found.")