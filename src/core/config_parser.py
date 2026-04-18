import yaml
from pydantic import BaseModel, ConfigDict
from pathlib import Path

class ChunkingConfig(BaseModel):
    method: str
    embedding_model: str
    breakpoint_threshold_type: str
    breakpoint_threshold_amount: float
    min_chunk_size: int
    max_chunk_size: int

class EmbeddingConfig(BaseModel):
    model: str
    batch_size: int
    vector_size: int

class QdrantConfig(BaseModel):
    collection_name: str
    distance: str

class PipelineConfig(BaseModel):
    checkpoint_dir: str
    log_level: str

class Settings(BaseModel):
    chunking: ChunkingConfig
    embedding: EmbeddingConfig
    qdrant: QdrantConfig
    pipeline: PipelineConfig

    model_config = ConfigDict(extra='ignore')

def load_config(config_path: str = "config/settings.yaml") -> Settings:
    """Đọc và xác thực cấu hình config/settings.yaml sử dụng Pydantic."""
    path = Path(config_path)
    if not path.exists():
        raise FileNotFoundError(f"Config file not found: {config_path}")
        
    with open(path, "r", encoding="utf-8") as f:
        config_dict = yaml.safe_load(f)
        
    return Settings(**config_dict)
