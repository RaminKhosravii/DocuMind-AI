"""Manual smoke test for embeddings, retrieval, and local answer generation."""
from ai_engine import ask_ai, get_embeddings, retrieve_relevant_chunks


def main() -> int:
    print("Checking semantic embeddings...")
    vectors = get_embeddings(
        ["مدیریت اسناد و اطلاعات", "هوش مصنوعی و تحلیل داده"]
    )
    print(f"Embedding count: {len(vectors)}")
    print(f"Vector dimensions: {len(vectors[0]) if vectors else 0}")

    document = """
    قوانین مرخصی کارکنان:
    کارکنان برای استفاده از مرخصی عادی باید حداقل سه روز قبل درخواست خود را ثبت کنند.
    شروع مرخصی تنها پس از تأیید مدیر امکان‌پذیر است.
    در شرایط اضطراری، کارمند باید در همان روز موضوع را به مدیر اطلاع دهد.
    """
    question = "برای مرخصی عادی چند روز زودتر باید درخواست بدهم؟"
    chunks = retrieve_relevant_chunks(question, document, top_k=5)
    print(f"Retrieved chunks: {len(chunks)}")
    for index, chunk in chunks:
        print(f"\nChunk {index + 1}:\n{chunk[:250]}")

    answer = ask_ai(question, document, relevant_chunks=chunks)
    print(f"\nAI answer:\n{answer}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
