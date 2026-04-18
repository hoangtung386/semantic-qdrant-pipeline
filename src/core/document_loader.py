from pathlib import Path
from typing import Tuple, Dict, Any
import frontmatter

from src.core.text_cleaner import clean_ocr_text

def process_markdown_file(file_path: str) -> Tuple[str, Dict[str, Any]]:
    """Đọc file .md 1 lần duy nhất, làm sạch và chiết xuất metadata."""
    parsed_file = frontmatter.load(file_path)
    
    cleaned_text = clean_ocr_text(parsed_file.content)
    
    metadata = dict(parsed_file.metadata)
    path = Path(file_path)
    metadata["source_file"] = path.name
    metadata["doc_id"] = path.stem
    
    return cleaned_text, metadata
