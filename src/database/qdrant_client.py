import hashlib
import uuid
from typing import List

from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct
from langchain_huggingface import HuggingFaceEmbeddings

from src.core.chunker import Chunk
from src.core.config_parser import QdrantConfig


def init_collection(client: QdrantClient, config: QdrantConfig, vector_size: int):
    """Tạo collection trên Qdrant DB nếu chưa tồn tại."""
    existing_collections = [c.name for c in client.get_collections().collections]
    
    selected_distance = Distance.COSINE
    if config.distance.lower() == "euclid":
        selected_distance = Distance.EUCLID
    elif config.distance.lower() == "dot":
        selected_distance = Distance.DOT
        
    if config.collection_name not in existing_collections:
        client.create_collection(
            collection_name=config.collection_name,
            vectors_config=VectorParams(size=vector_size, distance=selected_distance),
        )


def _generate_deterministic_id(text: str) -> str:
    """Sử dụng Hash MD5 lấy 16 byte đầu làm UUID ổn định, tránh duplicate trên DB."""
    md5_hash = hashlib.md5(text.encode('utf-8')).hexdigest()
    return str(uuid.UUID(md5_hash))


def upload_chunks(chunks: List[Chunk], 
                  client: QdrantClient,
                  embeddings_model: HuggingFaceEmbeddings, 
                  collection_name: str, 
                  batch_size: int = 64) -> int:
    """Mã hóa vector và upload theo lô lên Qdrant."""
    texts = [c.content for c in chunks]
    total_uploaded = 0
    
    for i in range(0, len(texts), batch_size):
        batch_texts = texts[i:i+batch_size]
        batch_chunks = chunks[i:i+batch_size]
        
        # Sử dụng đúng instance mô hình HuggingFaceEmbeddings để embed 
        vectors = embeddings_model.embed_documents(batch_texts)
        
        points = []
        for chunk, vector in zip(batch_chunks, vectors):
            point_id = _generate_deterministic_id(chunk.content)
            
            points.append(PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "content": chunk.content,
                    "chunk_index": chunk.chunk_index,
                    **chunk.metadata,
                }
            ))
            
        client.upsert(collection_name=collection_name, points=points)
        total_uploaded += len(points)
        
    return total_uploaded
