import json
from typing import Tuple
from .vision_utils import get_image_description, get_ui_structure
from .retrieval import retrieve_candidates_with_hyde, rerank_docs


def generate_user_guide(
    vision_model,
    text_model,
    embedding_model,
    cross_encoder,
    collection,
    user_question: str,
    image_bytes: bytes,
    top_k_docs: int = 5
) -> Tuple[str, str, str, dict]:
    image_description = get_image_description(vision_model, image_bytes)
    ui_structure = get_ui_structure(vision_model, image_bytes)

    query_with_ui = f"""
Câu hỏi: {user_question}

Mô tả màn hình (từ Vision):
{image_description}

Cấu trúc UI (JSON):
{json.dumps(ui_structure, ensure_ascii=False, indent=2)}
"""

    candidates = retrieve_candidates_with_hyde(
        embedding_model=embedding_model,
        collection=collection,
        query_with_ui=query_with_ui,
        text_model=text_model,
        n_results=8
    )

    top_docs = rerank_docs(
        cross_encoder=cross_encoder,
        query_with_ui=query_with_ui,
        candidate_docs=candidates,
        top_k=top_k_docs
    )

    docs_context = "\n\n---\n\n".join(top_docs) if top_docs else "(Không tìm thấy tài liệu liên quan.)"

    final_prompt = f"""
Bạn là trợ lý ảo hỗ trợ giáo viên sử dụng ứng dụng ClassIn, đặc biệt là tính năng Bài tập (Assignment).

Nhiệm vụ:
1. Đọc kỹ câu hỏi của giáo viên.
2. Phân tích mô tả màn hình và cấu trúc UI để hiểu giáo viên đang ở đâu trong hệ thống.
3. Dựa trên TÀI LIỆU THAM KHẢO, suy luận các bước thao tác phù hợp.
4. Cuối cùng, trình bày HƯỚNG DẪN CHO GIÁO VIÊN dưới dạng từng bước rõ ràng.

Hãy trình bày theo cấu trúc:

[PHÂN TÍCH NỘI BỘ]
- Tóm tắt câu hỏi
- Nhận định về màn hình hiện tại (tab, khu vực chính)
- Những phần tài liệu nào liên quan?
- Suy luận logic các bước cần thao tác

[HƯỚNG DẪN CHO GIÁO VIÊN]
- Bước 1: ...
- Bước 2: ...
- Bước 3: ...
- ...
- Lưu ý: (nếu có)

---

[CÂU HỎI GIÁO VIÊN]
{user_question}

[MÔ TẢ MÀN HÌNH (VISION)]
{image_description}

[CẤU TRÚC UI (JSON)]
{json.dumps(ui_structure, ensure_ascii=False, indent=2)}

[TÀI LIỆU THAM KHẢO TỪ CLASSIN]
{docs_context}
"""

    resp = text_model.generate_content(final_prompt)
    guide = resp.text

    return guide, image_description, docs_context, ui_structure
