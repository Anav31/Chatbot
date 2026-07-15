from app.services.kb_loader import KBLoader

loader = KBLoader(
    r"D:\Projects and Works\Projects from Papa\New Chatbot\Dotnet AI Chatbot\backend\app\knowledge_base\processed"
)

documents = loader.load_all_kb()

print(f"\nTotal KB Documents Loaded: {len(documents)}")

if documents:

    print("\nSample Document:\n")

    print(documents[0])

else:

    print("\nNo documents found.")