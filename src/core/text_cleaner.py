import re

def clean_ocr_text(text: str) -> str:
    """Làm sạch artifact từ OCR."""
    if not text:
        return ""
    
    # Xóa nhiều dòng trống liên tiếp (giữ lại tối đa 2 dòng rỗng = 1 đoạn)
    text = re.sub(r'\n{3,}', '\n\n', text)
    
    # Xóa ký tự khoảng trắng dư thừa
    text = re.sub(r'[^\S\n]+', ' ', text)
    
    # Nối từ bị ngắt dòng do OCR (ví dụ: in- \n formation -> information)
    text = re.sub(r'(\w)-\n(\w)', r'\1\2', text)
    
    return text.strip()
