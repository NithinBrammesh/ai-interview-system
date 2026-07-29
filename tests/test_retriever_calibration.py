# tests/test_retriever_calibration.py  (temporary — don't commit long-term)
from backend.app.rag.retriever import Retriever

def test_inspect_distances_for_calibration():
    r = Retriever()
    for q in ["Explain kafka", "What is supervised learning?", "Explain redis"]:
        chunks = r.retrieve(q, top_k=3)
        print(f"\nQuery: {q}")
        for c in chunks:
            print(f"  distance={c['distance']:.3f}  preview={c['document'][:80]}")