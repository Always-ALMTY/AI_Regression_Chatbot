"""
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load API key from .env
load_dotenv()

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


# Sample PCM regression failure
text = """
#CAN communication timeout was not detected.
#Expected timeout detection within 500 ms,
#but actual detection was not observed.
"""

# Generate embedding
response = client.embeddings.create(
    model="text-embedding-3-small",
    input=text
)

embedding = response.data[0].embedding

print("Embedding generated successfully!")
print("Vector dimensions:", len(embedding))
print("First 10 values:", embedding[:10])


"""