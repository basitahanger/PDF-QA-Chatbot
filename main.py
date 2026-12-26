import textwrap

from chatbot import get_answer, prepare_chatbot
from pdf_reader import check_file, read_pdf


def show_welcome():
    print("=" * 40)
    print("           ASSIGNMENT 2")
    print("            PDF CHATBOT")
    print("=" * 40)
    print("\nWelcome to the PDF Question Answering Chatbot!")


def load_chatbot():
    # Keep asking until a PDF loads or the user types exit
    while True:
        file_path = input("\nEnter PDF file path: ").strip().strip("\"'")

        if file_path.lower() == "exit":
            return None

        error = check_file(file_path)
        if error != "":
            print(error)
            continue

        print("\nLoading PDF...")
        print("Processing text...")
        chunks = read_pdf(file_path)

        print("Preparing chatbot...")
        vectorizer, vectors = prepare_chatbot(chunks)

        if vectorizer is None:
            print("Could not extract any text from this PDF.")
            print("It may be scanned, image-based, locked or damaged.")
            continue

        return chunks, vectorizer, vectors


def ask_questions(chunks, vectorizer, vectors):
    while True:
        question = input("\nYou: ").strip()

        if question.lower() == "exit":
            return

        if question == "":
            print("Please enter a question.")
            continue

        answer, page = get_answer(question, chunks, vectorizer, vectors)
        print()
        print(textwrap.fill("Bot: " + answer, width=60))

        if page is not None:
            print("\nPage:", page)


def main():
    show_welcome()
    result = load_chatbot()

    if result is not None:
        chunks, vectorizer, vectors = result
        print("\nPDF loaded successfully!")
        print("Chatbot is ready.")
        print("\nType 'exit' to stop the application.")
        ask_questions(chunks, vectorizer, vectors)

    print("\nBot: Goodbye!")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\n\nBot: Goodbye!")
