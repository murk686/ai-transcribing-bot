from sentence_transformers import SentenceTransformer
from transformers import pipeline
import faiss
import numpy as np
import re
from functools import lru_cache


# ---------------- LOAD MODELS (SAFE CACHE) ----------------
@lru_cache(maxsize=1)
def load_embedding_model():
    return SentenceTransformer("all-MiniLM-L6-v2")


@lru_cache(maxsize=1)
def load_qa_model():
    return pipeline(
        "text2text-generation",
        model="google/flan-t5-small",   # ✅ safe model
        device=-1
    )


# ---------------- SPLIT SENTENCES ----------------
def split_sentences(text):

    if not text:
        return []

    sentences = re.split(r'[.!?]', text)

    return [s.strip() for s in sentences if len(s.strip()) > 10]


# ---------------- CREATE VECTOR DB ----------------
def create_vector_db(text):

    embedding_model = load_embedding_model()   # ✅ moved here

    sentences = split_sentences(text)

    if len(sentences) == 0:
        return None, []

    embeddings = embedding_model.encode(
        sentences,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    index = faiss.IndexFlatIP(embeddings.shape[1])
    index.add(embeddings)

    return index, sentences


# ---------------- ASK QUESTION ----------------
def ask_question(question, index, sentences, top_k=5):

    if index is None or len(sentences) == 0:
        return "⚠️ No transcript available."

    embedding_model = load_embedding_model()
    qa_model = load_qa_model()

    question_embedding = embedding_model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    scores, indices = index.search(question_embedding, top_k)

    context_parts = [
        sentences[i] for i in indices[0] if i < len(sentences)
    ]

    if not context_parts:
        return "❌ No relevant information found."

    # ✅ limit context (important)
    context = " ".join(context_parts[:3])[:500]

    prompt = f"""
Answer the question based ONLY on the context.

Context:
{context}

Question:
{question}

Answer briefly:
"""

    try:
        result = qa_model(
            prompt,
            max_new_tokens=120,
            do_sample=False
        )

        answer = result[0]["generated_text"]

    except Exception as e:
        return f"⚠️ Error: {str(e)}"

    return answer.strip()