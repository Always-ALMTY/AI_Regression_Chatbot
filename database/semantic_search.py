
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI
from pinecone import Pinecone

# Load environment variables
PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=True)

# Initialize clients
openai_client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY")
)

pc = Pinecone(
    api_key=os.getenv("PINECONE_API_KEY")
)

index = pc.Index("pcm-regression-index")

# User query
query = "Find test cases related to CAN channel"

# Convert query into embedding
response = openai_client.embeddings.create(
    model="text-embedding-3-small",
    input=query
)

query_vector = response.data[0].embedding

# Search Pinecone
results = index.query(
    vector=query_vector,
    top_k=5,
    include_metadata=True
)

# Display results
print("\nSemantic Search Results")
print("-----------------------")

for match in results.matches:
    metadata = match.metadata

    print(f"\nTest Case ID : {metadata['test_case_id']}")
    print(f"Description : {metadata['description']}")
    print(f"Result      : {metadata['result']}")
    print(f"Failure     : {metadata['failure_details']}")
    print(f"Similarity  : {match.score:.4f}")
