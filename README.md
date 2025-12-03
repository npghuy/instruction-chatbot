# 🤖 Trợ lý Hướng dẫn ClassIn

Ứng dụng AI hỗ trợ hướng dẫn sử dụng các tính năng của ClassIn, đặc biệt là tính năng Bài tập.

## 📋 Yêu cầu hệ thống

- Python 3.9 trở lên
- Git
- UV (Python package installer)
- Google API Key (Gemini AI)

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
uv pip install streamlit google-generativeai chromadb sentence-transformers pillow python-dotenv markdownify beautifulsoup4 requests

# Hoặc sử dụng pyproject.toml
uv pip install -e .
```

### 4. Chuẩn bị dữ liệu

#### Cấu trúc thư mục dữ liệu:

```
classin_data/
├── pages/          # Các file markdown hướng dẫn
│   ├── huong-danhandbook.md
│   ├── huong-dantai-danh-sach-giao-vien-teacher-data-download.md
│   └── ...
└── images/         # Ảnh minh họa cho các hướng dẫn
    ├── huong-danhandbook/
    └── ...
```

#### Clone dữ liệu:

- Sao chép các file markdown vào thư mục `classin_data/pages/`
- Sao chép các ảnh minh họa vào `classin_data/images/`
- File `dataset.jsonl` chứa dữ liệu đã xử lý (tùy chọn)

### 5. Cấu hình API Key

Tạo file `.env` trong thư mục gốc của project:

```bash
# Tạo file .env
echo GOOGLE_API_KEY=your_google_api_key_here > .env
```

Hoặc tạo thủ công file `.env` với nội dung:

```env
GOOGLE_API_KEY=your_google_api_key_here
```

**Lưu ý:** 
- Lấy Google API Key tại: https://makersuite.google.com/app/apikey
- Đảm bảo API key có quyền truy cập Gemini AI

### 6. Chạy ứng dụng

```bash
# Kích hoạt virtual environment (nếu chưa kích hoạt)
.\uv\Scripts\activate

# Chạy Streamlit app
streamlit run app.py
```

Ứng dụng sẽ mở tại: http://localhost:8501

## 📂 Cấu trúc project

```
my-bot-master/
├── app.py                  # Ứng dụng Streamlit chính
├── pyproject.toml          # Cấu hình dependencies
├── .env                    # API keys (không commit)
├── README.md               # Hướng dẫn này
├── urls.txt                # Danh sách URLs tham khảo
├── secrect.md              # Ghi chú bí mật
├── classin_data/           # Dữ liệu knowledge base
│   ├── dataset.jsonl
│   ├── pages/              # File markdown hướng dẫn
│   └── images/             # Ảnh minh họa
├── crawl_data/             # Scripts crawl dữ liệu
│   └── crawler.py
├── documents/              # Tài liệu tham khảo
└── uv/                     # Virtual environment
```

## 🔧 Crawl dữ liệu mới

Nếu cần cập nhật hoặc crawl dữ liệu mới:

```bash
cd crawl_data
python crawler.py
```

## 📤 Đẩy project lên GitHub

### 1. Tạo repository mới trên GitHub

Truy cập https://github.com/new và tạo repository mới.

### 2. Cấu hình Git

```bash
# Khởi tạo Git (nếu chưa có)
git init

# Thêm remote repository
git remote add origin https://github.com/username/repository-name.git

# Hoặc với SSH
git remote add origin git@github.com:username/repository-name.git
```

### 3. Tạo file .gitignore

Tạo file `.gitignore` để loại trừ các file không cần thiết:

```gitignore
# Environment
uv/
venv/
env/
.venv/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python

# Environment variables (GIỮ .env.example, BỎ .env)
.env

# IDE
.vscode/
.idea/
*.swp
*.swo

# ChromaDB
chroma/
*.sqlite3

# OS
.DS_Store
Thumbs.db

# Logs
*.log

# Results
results/

# Specific files to keep
!urls.txt
```

### 4. Tạo file .env.example

Tạo template cho người khác:

```bash
echo "GOOGLE_API_KEY=your_api_key_here" > .env.example
```

### 5. Commit và push

```bash
# Thêm tất cả files
git add .

# Commit
git commit -m "Initial commit: ClassIn AI Assistant"

# Đẩy lên GitHub
git push -u origin main

# Nếu branch là master
git push -u origin master
```

### 6. Cập nhật code sau này

```bash
# Thêm thay đổi
git add .

# Commit với message mô tả
git commit -m "Mô tả thay đổi"

# Push lên GitHub
git push
```

## 🎯 Sử dụng ứng dụng

1. Chọn hoặc nhập câu hỏi về tính năng ClassIn
2. Upload ảnh màn hình giao diện
3. Nhấn "🚀 Tạo Hướng dẫn"
4. Xem hướng dẫn chi tiết được AI tạo ra

## 🛠️ Xử lý lỗi thường gặp

### Lỗi: ModuleNotFoundError

```bash
# Cài đặt lại dependencies
pip install -r requirements.txt
# Hoặc
uv pip install streamlit google-generativeai chromadb sentence-transformers
```

### Lỗi: GOOGLE_API_KEY not found

- Kiểm tra file `.env` có tồn tại
- Đảm bảo API key đúng format
- Restart ứng dụng sau khi cập nhật `.env`

### Lỗi: Knowledge base chưa sẵn sàng

- Kiểm tra thư mục `classin_data/pages/` có file `.md`
- Đảm bảo đường dẫn đúng trong `app.py`

## 📝 License

MIT License

## 👤 Tác giả

[Tên của bạn]

## 🤝 Đóng góp

Mọi đóng góp đều được chào đón! Hãy tạo Pull Request hoặc Issue.
