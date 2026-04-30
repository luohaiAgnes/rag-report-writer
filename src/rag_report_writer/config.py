from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]


@dataclass(frozen=True)
class PipelineConfig:
    knowledge_base_dir: Path = PROJECT_ROOT / "data" / "knowledge_base"
    prompt_dir: Path = PROJECT_ROOT / "prompts"
    output_dir: Path = PROJECT_ROOT / "outputs"
    top_k: int = 5
    chunk_size: int = 420
    chunk_overlap: int = 80
