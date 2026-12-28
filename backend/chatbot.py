
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

NO_ANSWER = "Sorry, I couldn't find relevant information in the PDF."


def prepare_chatbot(chunks):
    texts = []
    for chunk in chunks:
        texts.append(chunk["text"])

    # Stop words such as "what", "is" and "the" are ignored
    vectorizer = TfidfVectorizer(stop_words="english")

    try:
        vectors = vectorizer.fit_transform(texts)
    except ValueError:
        # Raised when there are no useful words to learn
        return None, None

    return vectorizer, vectors


def get_answer(question, chunks, vectorizer, vectors):
    if question.strip() == "":
        return "Please enter a question.", None

    # Use transform only, because the vectorizer is already fitted
    question_vector = vectorizer.transform([question])
    scores = cosine_similarity(question_vector, vectors)[0]

    best_index = scores.argmax()

    # A score of 0 means no important word matched
    if scores[best_index] <= 0:
        return NO_ANSWER, None

    best_chunk = chunks[best_index]
    return best_chunk["text"], best_chunk["page"]
