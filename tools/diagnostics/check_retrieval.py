"""Manual retrieval and answer smoke test using a short Persian sample."""
from ai_engine import ask_ai, retrieve_relevant_chunks, split_into_chunks


def main() -> int:
    context = """
    DocuMind AI یک نرم‌افزار مدیریت اسناد است.
    این نرم‌افزار با زبان پایتون توسعه داده شده است.
    هدف اصلی پروژه، جست‌وجو و تحلیل فایل‌ها به صورت آفلاین است.
    این نرم‌افزار از فرمت‌های PDF، DOCX، XLSX و PPTX پشتیبانی می‌کند.
    """
    question = "DocuMind AI از چه فرمت‌هایی پشتیبانی می‌کند؟"

    print(f"Chunk count: {len(split_into_chunks(context))}")
    chunks = retrieve_relevant_chunks(question, context)
    for index, chunk in chunks:
        print(f"\nChunk {index + 1}:\n{chunk}")

    print("\nGenerated answer:")
    print(ask_ai(question, context))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
