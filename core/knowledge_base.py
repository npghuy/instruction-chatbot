import os
import re
import chromadb

def setup_knowledge_base(
    embedding_model,
    docs_dir: str = "data/classin/pages",
    collection_name: str = "classin_assignment_docs"
):
    """
    Đọc tất cả .md trong docs_dir, chunk theo heading, embed và lưu vào ChromaDB.

    Trả về:
      - client: chromadb.Client
      - collection: chromadb.Collection
      hoặc (client, None) nếu không tìm thấy docs_dir.
    """
    client = chromadb.Client()

    if not os.path.exists(docs_dir):
        return client, None

    # Xóa collection cũ nếu tồn tại
    try:
        client.delete_collection(collection_name)
    except Exception:
        pass

    collection = client.get_or_create_collection(name=collection_name)

    for filename in os.listdir(docs_dir):
        if not filename.endswith(".md"):
            continue

        filepath = os.path.join(docs_dir, filename)
        with open(filepath, "r", encoding="utf-8") as f:
            full_content = f.read()

        # Bỏ hình ảnh trong markdown
        content_without_images = re.sub(r'!\[.*?\]\(.*?\)', '', full_content)

        # Tách theo heading cấp 1 '# '
        chunks = content_without_images.split("\n# ")
        processed_chunks = []
        if chunks:
            processed_chunks.append(chunks[0])
            for chunk in chunks[1:]:
                processed_chunks.append("# " + chunk)

        chunk_id_counter = 0
        for chunk in processed_chunks:
            text = chunk.strip()
            if len(text) <= 80:
                continue

            embedding = embedding_model.encode(text).tolist()
            chunk_id = f"{filename}_chunk_{chunk_id_counter}"

            collection.add(
                embeddings=[embedding],
                documents=[text],
                ids=[chunk_id],
            )
            chunk_id_counter += 1

    return client, collection
