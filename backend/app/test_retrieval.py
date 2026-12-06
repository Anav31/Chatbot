from app.services.kb_loader import KBLoader
from app.services.retrieval_service import RetrievalService
from app.core.config.settings import settings

loader = KBLoader(str(settings.KB_PATH))

documents = loader.load_all_kb()

retriever = RetrievalService(documents)

query = "Can I get placement after digital marketing?"

results = retriever.search(query)

print("\nTOP RETRIEVAL RESULTS:\n")

for result in results:

    print(f"Score: {result['score']:.4f}")

    print(result["document"]["intent"])

    print(result["document"]["answer"])

    print("-" * 50)