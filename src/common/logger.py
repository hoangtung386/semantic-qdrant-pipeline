import logging
import sys

def get_logger(name: str) -> logging.Logger:
    """Khởi tạo logger chuẩn với format chung."""
    logger = logging.getLogger(name)
    
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        
        # Stream handler (out to console)
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setFormatter(formatter)
        logger.addHandler(stream_handler)
        
        # Có thể thêm file handler nếu cần thiết
        # file_handler = logging.FileHandler("pipeline.log")
        # file_handler.setFormatter(formatter)
        # logger.addHandler(file_handler)
        
    return logger
