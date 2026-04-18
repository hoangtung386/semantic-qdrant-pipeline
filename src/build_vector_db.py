import os
from pathlib import Path
from qdrant_client import QdrantClient
from tqdm import tqdm

from src.common.logger import get_logger
from src.core.config_parser import load_config
from src.core.document_loader import process_markdown_file
from src.core.chunker import get_embeddings_model, build_chunker, chunk_document
from src.database.qdrant_client import init_collection, upload_chunks

logger = get_logger(__name__)

def run_pipeline(config_path: str = "config/settings.yaml"):
    """Thực thi pipeline xử lý dữ liệu và đẩy vào Vector DB."""
    logger.info("Khởi động pipeline...")
    
    # 1. Load config
    try:
        config = load_config(config_path)
    except Exception as e:
        logger.error(f"Lỗi đọc file cấu hình: {e}")
        return

    # 2. Khởi tạo Qdrant Client
    qdrant_url = os.getenv("QDRANT_URL", "http://localhost:6333")
    qdrant_key = os.getenv("QDRANT_API_KEY", None)
    
    try:
        client = QdrantClient(url=qdrant_url, api_key=qdrant_key)
        init_collection(
            client=client, 
            config=config.qdrant, 
            vector_size=config.embedding.vector_size
        )
        logger.info(f"Đã kết nối Qdrant tại collection: {config.qdrant.collection_name}")
    except Exception as e:
        logger.error(f"Không thể kết nối Qdrant: {e}")
        return
    
    # 3. Khởi tạo mô hình (Embedding model được load 1 lần duy nhất)
    logger.info(f"Đang tải model nhúng: {config.chunking.embedding_model}")
    embed_model = get_embeddings_model(config.chunking.embedding_model)
    chunker = build_chunker(config.chunking, embed_model)
    
    # 4. Tìm kiếm tài liệu markdown
    md_files = list(Path("data/raw").glob("**/*.md"))
    if not md_files:
        logger.warning("Không tìm thấy file .md nào trong thư mục data/raw/")
        return
        
    logger.info(f"Tìm thấy {len(md_files)} files markdown. Bắt đầu xử lý...")
    
    # 5. Xử lý từng tài liệu
    successful = 0
    for md_file in tqdm(md_files, desc="Đang xử lý tài liệu"):
        try:
            # Tiền xử lý
            text, meta = process_markdown_file(str(md_file))
            
            # Cắt đoạn
            chunks = chunk_document(text, meta, chunker)
            
            # Nhúng vector và đẩy lên db
            num_uploaded = upload_chunks(
                chunks=chunks,
                client=client,
                embeddings_model=embed_model,
                collection_name=config.qdrant.collection_name,
                batch_size=config.embedding.batch_size
            )
            
            successful += 1
            logger.debug(f"{md_file.name}: Đẩy thành công {num_uploaded} chunk.")
            
        except Exception as e:
            logger.error(f"Lỗi xảy ra trong quá trình xử lý file '{md_file.name}': {e}")
            continue
            
    logger.info(f"Pipeline hoàn tất: {successful}/{len(md_files)} tệp tin đã được xử lý xong.")

def main():
    import argparse
    from dotenv import load_dotenv

    # Nạp các biến tự động từ file .env vào môi trường
    load_dotenv()
    
    parser = argparse.ArgumentParser(description="Chạy hệ thống xử lý NLP Semantic Qdrant Pipeline")
    parser.add_argument(
        "--config", 
        type=str, 
        default="config/settings.yaml", 
        help="Đường dẫn trỏ đến settings.yaml. Mặc định là config/settings.yaml"
    )
    
    args = parser.parse_args()
    
    # Khởi động quy trình chính
    run_pipeline(config_path=args.config)

if __name__ == "__main__":
    main()
