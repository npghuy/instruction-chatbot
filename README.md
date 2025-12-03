# 🤖 Trợ lý Hướng dẫn ClassIn (Vision + RAG)

Ứng dụng AI hỗ trợ giáo viên sử dụng các tính năng của ClassIn, đặc biệt là tính năng Bài tập (Assignment), với khả năng:

- Hiểu câu hỏi bằng tiếng Việt
- Phân tích ảnh chụp màn hình UI ClassIn (Vision)
- Truy xuất kiến thức từ tài liệu ClassIn (RAG với HyDE + Re-ranker)
- Sinh hướng dẫn chi tiết theo từng bước (CoT – Chain of Thought)

---

## 📋 Yêu cầu hệ thống

- Python **3.9 trở lên**
- Git
- [UV](https://github.com/astral-sh/uv) (trình quản lý môi trường & packages cho Python)
- Google API Key (Gemini AI)

---

## 🚀 Hướng dẫn cài đặt

### 1. Clone repository

```bash
git clone <repository-url>
cd my-bot-master
```

### 2. Tạo môi trường ảo với UV

```bash
# Cài đặt UV (nếu chưa có)
pip install uv

# Tạo virtual environment
uv venv uv

# Kích hoạt virtual environment
# Trên Windows PowerShell:
.\uv\Scripts\activate

# Trên Linux/Mac:
source uv/bin/activate
```

### 3. Cài đặt dependencies

```bash
# Cài đặt tất cả packages cần thiết
uv pip install streamlit google-generativeai chromadb sentence-transformers pillow python-dotenv markdownify beautifulsoup4 requests torch torchvision

# Hoặc sử dụng pyproject.toml (nếu đã cấu hình)
uv pip install -e .
```

---

## 📦 Chuẩn bị dữ liệu (Knowledge Base)

Ứng dụng sử dụng dữ liệu đã crawl sẵn từ trang hướng dẫn ClassIn, lưu ở thư mục `data/classin`.

### Cấu trúc thư mục dữ liệu

```bash
data/classin/
├── pages/          # Các file markdown hướng dẫn (nội dung chính để RAG)
│   ├── huong-danhandbook.md
│   ├── huong-dantai-danh-sach-giao-vien-teacher-data-download.md
│   └── ...
├── images/         # Ảnh minh họa đi kèm (không index vào KB)
│   ├── huong-danhandbook/
│   └── ...
└── dataset.jsonl   # (Tuỳ chọn) dữ liệu tổng hợp cho training khác
```

- Sao chép các file `.md` vào `data/classin/pages/`
- Sao chép các ảnh minh họa vào `data/classin/images/`
- Đảm bảo ít nhất 1 file `.md` tồn tại trong `data/classin/pages/` để build knowledge base

---

## 🔑 Cấu hình API Key (Gemini)

Tạo file `.env` trong thư mục gốc của project:

```bash
# Tạo file .env (cách nhanh trên Linux/Mac)
echo GOOGLE_API_KEY=your_google_api_key_here > .env
```

Hoặc tạo thủ công file `.env` với nội dung:

```env
GOOGLE_API_KEY=your_google_api_key_here
```

Lưu ý:

- Lấy API Key tại: https://makersuite.google.com/app/apikey
- Đảm bảo API key có quyền truy cập Gemini models
- Không commit file `.env` lên Git

---

## 🧠 Kiến trúc hệ thống (High-level)

Ứng dụng được tổ chức theo kiến trúc modular, gồm các thành phần chính:

1. Vision + UI Structure (`vision_utils.py`)
    - `get_image_description()`: dùng Gemini Vision mô tả giao diện người dùng (UI): nút, tab, menu, text…
    - `get_ui_structure()`: dùng Gemini Vision để sinh JSON cấu trúc UI, ví dụ:

```json
{
  "screen_title": "Assignment settings",
  "elements": [
     {
        "id": "tab_ai_write",
        "type": "tab",
        "text": "AI Giúp tôi viết",
        "role": "navigation",
        "state": "selected"
     }
  ]
}
```

2. Knowledge Base (RAG) (`knowledge_base.py`)
    - Đọc tất cả file `.md` trong `data/classin/pages/`
    - Loại bỏ phần ảnh trong Markdown
    - Tách nội dung theo heading cấp 1 (`#`)
    - Dùng SentenceTransformer (`all-MiniLM-L6-v2`) để tạo embedding
    - Lưu vào ChromaDB collection `classin_assignment_docs`

3. HyDE + Retrieval + Re-ranker (`retrieval.py`)
    - Build `query_with_ui` từ: câu hỏi người dùng + mô tả ảnh + JSON cấu trúc UI
    - HyDE: dùng Gemini tạo hypothetical answer (đoạn trả lời giả, giống docs)
    - Embed cả `query_with_ui` và hypothetical answer, query Chroma với 2 vector → lấy candidate docs
    - Re-ranker (Cross-Encoder): dùng `cross-encoder/ms-marco-MiniLM-L-6-v2` re-rank `(query_with_ui, doc)` → chọn top-k docs liên quan nhất

4. CoT Answer Generation (`guide_generator.py`)
    - Kết hợp: câu hỏi + mô tả ảnh + UI JSON + các đoạn docs sau re-rank
    - Prompt theo kiểu Chain-of-Thought:
      - [PHÂN TÍCH NỘI BỘ]: model suy luận
      - [HƯỚNG DẪN CHO GIÁO VIÊN]: hướng dẫn step-by-step, rõ ràng, dễ làm theo

---

## 🧩 Cấu trúc project (code)

```bash
my-bot-master/
├── app.py                  # Ứng dụng Streamlit chính (UI + wiring)
├── config.py               # Cấu hình Gemini & loaders cho models
├── knowledge_base.py       # Build & load ChromaDB từ data/classin/pages
├── vision_utils.py         # Hàm Vision: mô tả ảnh + trích JSON UI
├── retrieval.py            # HyDE + bi-encoder retrieval + cross-encoder re-ranker
├── guide_generator.py      # Orchestrator: Vision + RAG + CoT → final answer
├── pyproject.toml          # (Tuỳ chọn) cấu hình project cho UV / pip
├── .env                    # API keys (KHÔNG commit)
├── .env.example            # Template cho người dùng khác
├── README.md               # Hướng dẫn sử dụng (file này)
├── urls.txt                # Danh sách URLs dùng để crawl dữ liệu ClassIn
├── secrect.md              # Ghi chú riêng (đừng commit nếu chứa sensitive)
├── data/classin/           # Knowledge base dữ liệu ClassIn (Markdown + ảnh)
│   ├── dataset.jsonl
│   ├── pages/              # File markdown hướng dẫn
│   └── images/             # Ảnh minh họa
├── crawler/                # Scripts crawl dữ liệu (crawler.py)
│   ├── crawler.py
│   └── urls.txt
└── uv/                     # Virtual environment (tự tạo, không commit)
```

---

## 🔧 Crawl dữ liệu mới

Script crawl được đặt trong thư mục `crawler/` (ví dụ `crawler.py` đã chỉnh selector `betterdocs-entry-content` và lưu sang `data/classin/`).

Ví dụ:

```bash
cd crawler

# Crawl các URL trong urls.txt và lưu về data/classin/
python crawler.py ../data/classin --file urls.txt
```

Hoặc crawl 1–n URL cụ thể:

```bash
python crawler.py ../data/classin \
  https://classin.vn/huong-dan/thiet-lap-bai-tap-assignment-tu-lms-tren-classin/
```

Sau khi crawl xong, đảm bảo các file `.md` đã nằm trong `data/classin/pages/`, sau đó chạy lại app.

---

## ▶️ Chạy ứng dụng

```bash
# Kích hoạt virtual environment (nếu chưa kích hoạt)
.\uv\Scripts\activate    # Windows
# hoặc
source uv/bin/activate   # Linux/Mac

# Chạy Streamlit app
streamlit run app.py
```

Ứng dụng mặc định chạy tại: 👉 http://localhost:8501

---

## 🎯 Cách sử dụng

- Mở ứng dụng trên browser
- Chọn hoặc nhập câu hỏi liên quan đến tính năng Bài tập trên ClassIn
- Upload ảnh màn hình giao diện ClassIn (màn hình bạn đang gặp vấn đề)
- Nhấn nút "🚀 Tạo Hướng dẫn"
- Xem:
  - Hướng dẫn chi tiết (step-by-step)
  - (Tuỳ chọn) Mở phần Debug để xem: mô tả ảnh (Vision), JSON cấu trúc UI, các đoạn tài liệu được sử dụng

---

## 🛠️ Xử lý lỗi thường gặp

1. RuntimeError: Không tìm thấy GOOGLE_API_KEY
    - Kiểm tra file `.env` có nằm trong thư mục gốc project hay không
    - Kiểm tra biến:

```env
GOOGLE_API_KEY=your_google_api_key_here
```

    - Restart lại ứng dụng sau khi chỉnh `.env`

2. Knowledge base chưa sẵn sàng
    - Kiểm tra thư mục `data/classin/pages/`:
      - Có ít nhất 1 file `.md` chưa?
      - Đường dẫn trong `setup_knowledge_base(docs_dir="data/classin/pages")` có đúng không?
    - Nếu vừa mới crawl, hãy chắc chắn:
      - Đã lưu đúng vào `data/classin/pages/`
      - Sau đó restart app để build lại KB

3. ModuleNotFoundError
    - Cài lại dependencies:

```bash
uv pip install streamlit google-generativeai chromadb sentence-transformers pillow python-dotenv markdownify beautifulsoup4 requests torch torchvision
```

    - Hoặc nếu dùng pip bình thường:

```bash
pip install -r requirements.txt
```

---

## 📤 Đẩy project lên GitHub (tuỳ chọn)

```bash
# Khởi tạo Git (nếu chưa có)
git init

# Thêm remote repository
git remote add origin https://github.com/username/repository-name.git
# Hoặc với SSH
git remote add origin git@github.com:username/repository-name.git

# .gitignore khuyên dùng
echo "uv/`nvenv/`nenv/`n.venv/`n__pycache__/`n*.py[cod]`n*$py.class`n*.so`n.Python`n.env`n.vscode/`n.idea/`n*.swp`n*.swo`nchroma/`n*.sqlite3`n.DS_Store`nThumbs.db`n*.log`nresults/" > .gitignore

# Tạo file .env.example
echo "GOOGLE_API_KEY=your_api_key_here" > .env.example

# Commit và push
git add .
git commit -m "Initial commit: ClassIn AI Assistant (Vision + RAG)"
git branch -M main
git push -u origin main
```

---

## 📝 License

MIT License

## 👤 Tác giả

[Tên của bạn]

## 🤝 Đóng góp

Mọi đóng góp đều được chào đón! Hãy tạo Pull Request hoặc Issue.
