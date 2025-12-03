import os
from dotenv import load_dotenv
import google.generativeai as genai
from sentence_transformers import SentenceTransformer, CrossEncoder

# Gọi load_dotenv sớm
load_dotenv()

def configure_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise RuntimeError("Không tìm thấy GOOGLE_API_KEY trong môi trường.")
    genai.configure(api_key=api_key)

def load_gemini_models():
    """
    Trả về:
      - vision_model: dùng cho image + text
      - text_model:   dùng cho text (CoT, HyDE, answer)
    """
    text_model = genai.GenerativeModel("gemini-2.5-flash")
    vision_model = text_model  # dùng chung flash multi-modal
    return vision_model, text_model

def load_embedding_model():
    # Bi-encoder dùng cho indexing & retrieval
    return SentenceTransformer("all-MiniLM-L6-v2")

def load_cross_encoder():
    # Cross-encoder re-ranker
    return CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
