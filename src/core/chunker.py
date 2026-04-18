from dataclasses import dataclass
from typing import List, Dict, Any

from langchain_experimental.text_splitter import SemanticChunker
from langchain_huggingface import HuggingFaceEmbeddings

from src.core.config_parser import ChunkingConfig

@dataclass
class Chunk:
    content: str
    metadata: Dict[str, Any]
    chunk_index: int


def get_embeddings_model(model_name: str) -> HuggingFaceEmbeddings:
    """Tải và trả về model nhúng. Để tối ưu RAM, dùng chung 1 instance."""
    return HuggingFaceEmbeddings(model_name=model_name)


def build_chunker(config: ChunkingConfig, embeddings: HuggingFaceEmbeddings) -> SemanticChunker:
    """Khởi tạo trình SemanticChunker."""
    return SemanticChunker(
        embeddings=embeddings,
        breakpoint_threshold_type=config.breakpoint_threshold_type,
        breakpoint_threshold_amount=config.breakpoint_threshold_amount,
    )


def chunk_document(text: str, metadata: Dict[str, Any], chunker: SemanticChunker) -> List[Chunk]:
    """Cắt nhỏ đoạn văn bản ra thành nhiều chunk tương thích ngữ nghĩa."""
    docs = chunker.create_documents([text])
    
    return [
        Chunk(
            content=doc.page_content,
            metadata={**metadata, "char_count": len(doc.page_content)},
            chunk_index=i
        )
        for i, doc in enumerate(docs)
    ]
