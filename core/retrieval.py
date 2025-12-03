from typing import List


def generate_hypothetical_answer(text_model, query_with_ui: str) -> str:
    prompt = f"""
    Hãy viết một đoạn hướng dẫn (200-300 từ) như tài liệu chính thức ClassIn,
    trả lời câu hỏi và ngữ cảnh UI sau đây.

    Không cần đảm bảo 100% chính xác, chỉ cần có vẻ hợp lý, mô tả cách thao tác.

    [NỘI DUNG]
    {query_with_ui}
    """
    resp = text_model.generate_content(prompt)
    return resp.text


def retrieve_candidates_with_hyde(
    embedding_model,
    collection,
    query_with_ui: str,
    text_model,
    n_results: int = 5
) -> List[str]:
    if collection is None:
        return []

    query_emb = embedding_model.encode(query_with_ui).tolist()

    hypo_answer = generate_hypothetical_answer(text_model, query_with_ui)
    hypo_emb = embedding_model.encode(hypo_answer).tolist()

    results = collection.query(
        query_embeddings=[query_emb, hypo_emb],
        n_results=n_results,
    )

    docs_nested = results.get("documents", [])
    candidate_docs = []
    for docs in docs_nested:
        for d in docs:
            if d not in candidate_docs:
                candidate_docs.append(d)

    return candidate_docs


def rerank_docs(
    cross_encoder,
    query_with_ui: str,
    candidate_docs: List[str],
    top_k: int = 5
) -> List[str]:
    if not candidate_docs:
        return []

    pairs = [(query_with_ui, doc) for doc in candidate_docs]
    scores = cross_encoder.predict(pairs)

    ranked = sorted(
        zip(candidate_docs, scores),
        key=lambda x: x[1],
        reverse=True
    )

    top_docs = [doc for doc, _ in ranked[:top_k]]
    return top_docs
