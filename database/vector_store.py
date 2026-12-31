
import json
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

pinecone_client = Pinecone(
    api_key=os.getenv("PINECONE_API_KEY")
)

index = pinecone_client.Index("pcm-regression-index")

# Load regression JSON
json_path = PROJECT_ROOT / "data" / "processed" / "Build_101_results.json"

with open(json_path, "r", encoding="utf-8") as file:
    test_results = json.load(file)

# Generate and upload embeddings
vectors = []

for test in test_results:

    text = (
        f"Test Case: {test['test_case_id']}. "
        f"Description: {test['description']}. "
        f"Result: {test['result']}. "
        f"Failure Details: {test['failure_details']}"
    )

    response = openai_client.embeddings.create(
        model="text-embedding-3-small",
        input=text
    )

    embedding = response.data[0].embedding

    vectors.append({
        "id": test["test_case_id"],
        "values": embedding,
        "metadata": test
    })

# Upload to Pinecone
index.upsert(vectors=vectors)

print(f"Successfully uploaded {len(vectors)} test cases!")

# Verify upload
stats = index.describe_index_stats()

print("Total vectors in Pinecone:", stats.total_vector_count)
