"""Retrieval + prompt + LLM call: answer a question based on the retrieved chunks."""

from retriever import retrieve


def answer(question):
    raise NotImplementedError


if __name__ == "__main__":
    question = input("Question: ")
    print(answer(question))
