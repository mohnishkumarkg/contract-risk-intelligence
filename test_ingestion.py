from src.ingestion.document_loader import discover_documents



accepted, rejected = discover_documents("data/raw")

print("\nAccepted:", len(accepted))
print("Rejected:", len(rejected))
print("Total documents accepted:", len(accepted))
print("Total documents rejected:", len(rejected))
for accepted in accepted:
    print(accepted)
for rejected in rejected:
    print(rejected)
    