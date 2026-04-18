# Semantic Qdrant Pipeline

Dự án này là một Data Pipeline hoàn chỉnh dùng để tự động hóa quá trình xử lý tài liệu (đặc biệt là Markdown), chia nhỏ (chunking), nhúng vector (embedding) và lưu trữ vào Vector Database (Qdrant). Khung hệ thống này là tiền đề hoàn hảo cho các ứng dụng **RAG** (Retrieval-Augmented Generation).

## Tính năng chính

- **Preprocessing (Tiền xử lý):** Đọc nội dung Markdown, bóc tách và trích xuất Metadata (Frontmatter), đồng thời dọn dẹp các lỗi văn bản phổ biến sinh ra do OCR (nếu có). Tránh I/O read nhiều lần.
- **Semantic Chunking:** Cắt tài liệu dựa trên ngữ nghĩa (sự thay đổi văn cảnh) thay vì số lượng từ cố định, giúp giữ lại các ý hoàn chỉnh.
- **Biểu diễn nhúng (Embedding):** Sử dụng mô hình `paraphrase-multilingual-mpnet-base-v2` chuyên dụng (HuggingFace Embeddings), hỗ trợ tìm kiếm ngữ nghĩa đa ngôn ngữ tối ưu trên bộ nhớ RAM.
- **Qdrant Vector DB:** Tự động embed theo lô (batching) và hash chuỗi ổn định (Deterministic ID) để upsert vào Qdrant Cloud.

---

## Cấu trúc thư mục

```text
semantic-qdrant-pipeline/
├── config/
│   └── settings.yaml          # Cấu hình Chunking, Embedding và Qdrant
├── data/
│   ├── chunks/                # Dữ liệu đã chia chunk
│   ├── processed/             # Dữ liệu đã làm sạch
│   └── raw/                   # [*Đưa file MD của bạn vào đây*]
├── src/
│   ├── build_vector_db.py     # Script pipeline chính điều phối mọi tác vụ
│   ├── common/                # Shared utilities, Logger
│   ├── core/                  # Core Business Logic: Parser, Chunker, Cleaner,...
│   └── database/              # Qdrant client connection
├── .env.example               # Biến môi trường mẫu
├── pyproject.toml             # Quản lý Package bằng UV
└── README.md                  # Tài liệu dự án
```

---

## Hướng dẫn cài đặt (Sử dụng UV)

Chúng tôi đã chuyển đổi sang sử dụng không gian làm việc `uv` cho dự án này nhờ tốc độ vượt trội trong giải quyết dependencies:

1. **Clone repository và di chuyển vào thư mục dự án:**

```bash
cd semantic-qdrant-pipeline
```

2. **Cài đặt dependencies bằng `uv`:**

*(Nếu máy chưa có `uv`, hãy tham khảo hướng dẫn cài đặt uv: `curl -LsSf https://astral.sh/uv/install.sh | sh`)*

```bash
# Khởi tạo và cài đặt toàn bộ phụ thuộc từ pyproject.toml
uv sync
```

3. **Thiết lập biến môi trường:**
Copy `.env.example` tạo thành file `.env` ở thư mục gốc của dự án:

```bash
cp .env.example .env
```

Rồi điền thông tin sau vào:
```env
QDRANT_URL=http://localhost:6333
QDRANT_API_KEY=your_api_key_here
HF_TOKEN=your_huggingface_access_token_here
```

---

## Cấu hình

Tùy chỉnh hệ thống thông qua `config/settings.yaml`. Tại đây, bạn có thể chỉnh sửa:

- Phương pháp chia chunk (`method: semantic`).
- Mô hình embedding (`model`).
- Tên collection (`collection_name`) lưu trên Qdrant.

---

## Hướng dẫn cách chạy dự án

### Bước 1: Đưa dữ liệu đầu vào
Chép toàn bộ các tài liệu gốc dạng file đuôi `.md` mà bạn muốn lưu vào thư mục `data/raw/`.

### Bước 2: Chạy Pipeline
Dự án đã đựợc cấu hình sẵn Entry point script bằng `uv`. Gọi terminal với quyền của uv run:

```bash
uv run run-pipeline
```

Hoặc nếu bạn muốn trỏ sang file config custom:

```bash
uv run run-pipeline --config config/advanced_settings.yaml
```

> **Ghi chú**: Trong quá trình chạy, hệ thống sẽ log toàn diện để theo dõi luồng xử lý và việc đẩy chunk lên Qdrant thành công hay chưa mà không bị crash giữa chừng do lỗi file thiểu số.
