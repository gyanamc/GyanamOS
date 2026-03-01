import os
from memory.vector_store import upsert_memory, query_memory
from dotenv import load_dotenv

def test_memory():
    # Load env from brain/.env for testing
    env_path = os.path.join(os.path.dirname(__file__), 'brain', '.env')
    load_dotenv(dotenv_path=env_path)

    print("Test 1: Upserting intent...")
    record_id = upsert_memory(
        text="I want to buy a house in 2028.",
        namespace="user-intent-registry",
        metadata={"category": "finance"}
    )
    print(f"Upserted. Record ID: {record_id}")
    if "Error" in str(record_id) or "not initialized" in str(record_id):
        return

    print("\nTest 2: Querying intent...")
    results = query_memory("home ownership", "user-intent-registry", top_k=1)
    for r in results:
        print(f"Match: {r['text']} (Score: {r['score']})")


if __name__ == "__main__":
    test_memory()
