import os
import uuid
from typing import List, Dict, Any
from pinecone import Pinecone
from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv

# Load environment variables (mostly for standalone testing)
# We need to load it here so the global initialization catches it.
env_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'brain', '.env')
load_dotenv(dotenv_path=env_path)

# Initialize Pinecone and Embeddings
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index_name = "gyanam-os"  # We assume a standard internal name for the serverless index or reference the URL directly if custom built.

# Try to connect to the index (Assuming it exists, or create logic can be added later as needed)
try:
    index = pc.Index(host=os.getenv("PINECONE_INDEX"))
except Exception as e:
    print(f"Warning: Could not connect to Pinecone index: {e}")
    index = None

embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

def upsert_memory(text: str, namespace: str, metadata: Dict[str, Any] = None) -> str:
    """
    Embeds and stores text into the specified Pinecone namespace.
    
    Namespaces:
    - user-intent-registry
    - operational-preferences
    - document-context
    """
    if not index:
         return "Pinecone index not initialized."

    if metadata is None:
        metadata = {}
    
    metadata["text"] = text

    # Generate embedding
    vector = embeddings.embed_query(text)
    
    # Generate unique ID
    record_id = str(uuid.uuid4())
    
    # Upsert
    index.upsert(
        vectors=[{"id": record_id, "values": vector, "metadata": metadata}],
        namespace=namespace
    )
    
    return record_id

def query_memory(query: str, namespace: str, top_k: int = 3) -> List[Dict[str, Any]]:
    """
    Queries the specified namespace for semantic matches.
    """
    if not index:
         return []

    # Generate embedding
    vector = embeddings.embed_query(query)
    
    # Query
    results = index.query(
        vector=vector,
        namespace=namespace,
        top_k=top_k,
        include_metadata=True
    )
    
    # Format results
    memories = []
    for match in results.get("matches", []):
        metadata = match.get("metadata", {})
        memories.append({
            "id": match.get("id"),
            "score": match.get("score"),
            "text": metadata.get("text", ""),
            **metadata
        })
        
    return memories
