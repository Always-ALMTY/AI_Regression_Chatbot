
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


def classify_question(question):

    question = question.lower()

    statistical_keywords = [
        "how many",
        "total",
        "count",
        "percentage",
        "pass rate",
        "failure rate",
        "test units",
        "failed",
        "passed"
    ]

    if any(keyword in question for keyword in statistical_keywords):
        return "statistics"

    return "rag"


import json

def get_regression_statistics():

    json_path = PROJECT_ROOT / "data" / "processed" / "Build_101_results.json"

    with open(json_path, "r", encoding="utf-8") as file:
        test_results = json.load(file)

    total = len(test_results)

    passed = sum(
        1 for test in test_results
        if test["result"].upper() == "PASS"
    )

    failed = sum(
        1 for test in test_results
        if test["result"].upper() == "FAIL"
    )

    test_units = set(
        test["test_unit"] for test in test_results
    )

    return {
        "total_test_cases": total,
        "passed": passed,
        "failed": failed,
        "pass_percentage": round((passed / total) * 100, 2) if total else 0,
        "fail_percentage": round((failed / total) * 100, 2) if total else 0,
        "total_test_units": len(test_units),
        "test_units": sorted(test_units)
    }




if __name__ == "__main__":

    stats = get_regression_statistics()






def ask_regression_chatbot(question):

    # Step 1: Identify question type
    question_type = classify_question(question)

    # Step 2: Handle statistical questions
    if question_type == "statistics":

        stats = get_regression_statistics()

        completion = openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an automotive regression analysis assistant. "
                        "Answer using only the supplied statistics. "
                        "Do not change or invent numerical values."
                    )
                },
                {
                    "role": "user",
                    "content": f"""
                    Regression Statistics:
                    {stats}

                    Question:
                    {question}
                    """
                }
            ],
            temperature=0
        )

        return completion.choices[0].message.content

    # Step 3: Handle analytical questions using RAG
    response = openai_client.embeddings.create(
        model="text-embedding-3-small",
        input=question
    )

    query_vector = response.data[0].embedding

    search_results = index.query(
        vector=query_vector,
        top_k=5,
        include_metadata=True
    )

    context = "\n".join(
        str(match.metadata)
        for match in search_results.matches
    )

    completion = openai_client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are an automotive PCM regression analysis assistant. "
                    "Answer using only the supplied regression context. "
                    "If information is unavailable, say so. "
                    "Mention relevant test case IDs and failure details."
                )
            },
            {
                "role": "user",
                "content": f"""
                Regression Context:
                {context}

                Question:
                {question}
                """
            }
        ],
        temperature=0
    )

    return completion.choices[0].message.content

questions = [
    "How many test cases failed?",
    "What is the pass percentage?",
    "How many test units are there?",
    "Why did TC_PCM_002 fail?"
]

for question in questions:
    print("\nQuestion:", question)
    print("Answer:", ask_regression_chatbot(question))


if __name__ == "__main__":

    question = "How many test units are there in total and how many test cases are failed in each ?"

    answer = ask_regression_chatbot(question)

    print("\nPCM Regression Chatbot")
    print("----------------------")
    print("Question:", question)
    print("\nAnswer:", answer)
