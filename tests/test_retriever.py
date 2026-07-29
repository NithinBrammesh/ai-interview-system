from backend.app.rag.retriever import Retriever


def main():

    retriever = Retriever()

    query = "What is supervised learning?"

    results = retriever.retrieve(
        query=query,
        top_k=5
    )

    print("=" * 80)
    print("SEARCH RESULTS")
    print("=" * 80)

    for index, result in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("-" * 80)

        print("Distance :", result["distance"])

        print("Metadata :", result["metadata"])

        print("\nDocument:\n")

        print(result["document"])


if __name__ == "__main__":
    main()