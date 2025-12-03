# app.py
import io
import streamlit as st
from PIL import Image

from core.config import (
    configure_gemini,
    load_gemini_models,
    load_embedding_model,
    load_cross_encoder,
)
from core.knowledge_base import setup_knowledge_base
from core.guide_generator import generate_user_guide

# ===========================
# 1. CẤU HÌNH GEMINI & MODELS
# ===========================
st.set_page_config(layout="wide", page_title="Trợ lý Hướng dẫn ClassIn")

try:
    configure_gemini()
except RuntimeError as e:
    st.error(str(e))
    st.stop()


@st.cache_resource
def init_models_and_kb():
    # Load models
    vision_model, text_model = load_gemini_models()
    embedding_model = load_embedding_model()
    cross_encoder = load_cross_encoder()

    # Build knowledge base từ data/classin/pages
    client, collection = setup_knowledge_base(
        embedding_model=embedding_model,
        docs_dir="data/classin/pages",
        collection_name="classin_assignment_docs",
    )

    return vision_model, text_model, embedding_model, cross_encoder, client, collection


vision_model, text_model, embedding_model, cross_encoder, chroma_client, collection = init_models_and_kb()

knowledge_base_ready = collection is not None

# ===========================
# 2. GIAO DIỆN STREAMLIT
# ===========================
st.title("🤖 Trợ lý Hướng dẫn Tính năng Bài tập - ClassIn (Vision + RAG)")

if knowledge_base_ready:
    st.sidebar.success("✅ Knowledge base đã sẵn sàng (data/classin/pages)")
else:
    st.sidebar.error("🚨 Không tìm thấy data/classin/pages hoặc collection rỗng")

col1, col2 = st.columns([0.4, 0.6])

# -------- Cột trái: Input --------
with col1:
    st.header("Yêu cầu của bạn")

    sample_questions = [
        "Làm thế nào để dùng AI Giúp tôi viết?",
        "Hướng dẫn cách cài đặt nâng cao cho bài tập.",
        "Làm sao để xem lại bài làm của học sinh?",
        "AI có thể giúp tôi chấm bài như thế nào?",
    ]

    user_question = st.selectbox("Chọn câu hỏi mẫu:", sample_questions, index=0)
    user_question_custom = st.text_input("Hoặc nhập câu hỏi của bạn:", "")

    if user_question_custom.strip():
        user_question = user_question_custom.strip()

    uploaded_file = st.file_uploader(
        "Tải ảnh màn hình (UI ClassIn liên quan đến Bài tập)",
        type=["png", "jpg", "jpeg"],
    )

    image_bytes = None
    if uploaded_file is not None:
        image_bytes = uploaded_file.getvalue()
        st.image(
            Image.open(io.BytesIO(image_bytes)),
            caption="Ảnh bạn đã tải",
            use_column_width=True,
        )

# -------- Cột phải: Output --------
with col2:
    st.header("Hướng dẫn từ AI")

    if st.button("🚀 Tạo Hướng dẫn", use_container_width=True):
        if not knowledge_base_ready:
            st.error("Knowledge base chưa sẵn sàng. Kiểm tra lại thư mục data/classin/pages.")
        elif not image_bytes:
            st.error("⚠️ Vui lòng tải ảnh màn hình.")
        elif not user_question.strip():
            st.error("⚠️ Vui lòng nhập câu hỏi.")
        else:
            with st.spinner("⏳ Đang phân tích ảnh và truy xuất tài liệu..."):
                try:
                    guide, img_desc, docs_ctx, ui_struct = generate_user_guide(
                        vision_model=vision_model,
                        text_model=text_model,
                        embedding_model=embedding_model,
                        cross_encoder=cross_encoder,
                        collection=collection,
                        user_question=user_question,
                        image_bytes=image_bytes,
                        top_k_docs=5,
                    )

                    st.subheader("✅ Hướng dẫn chi tiết")
                    st.markdown(guide)

                    with st.expander("🔍 Debug / Giải thích nội bộ", expanded=False):
                        st.markdown("**Mô tả ảnh (Vision):**")
                        st.text_area("Image description", img_desc, height=150)

                        st.markdown("**UI structure (JSON):**")
                        st.json(ui_struct)

                        st.markdown("**Docs tham khảo (sau khi re-rank):**")
                        st.text_area("Docs context", docs_ctx, height=200)

                except Exception as e:
                    st.error(f"Đã xảy ra lỗi: {e}")
