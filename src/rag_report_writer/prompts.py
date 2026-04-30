from __future__ import annotations

from pathlib import Path


class PromptLibrary:
    def __init__(self, prompt_dir: Path):
        self.prompt_dir = prompt_dir

    def load(self, name: str) -> str:
        path = self.prompt_dir / name
        if not path.exists():
            raise FileNotFoundError(f"Prompt template not found: {path}")
        return path.read_text(encoding="utf-8")

    def render(self, name: str, **kwargs: object) -> str:
        template = self.load(name)
        return template.format(**kwargs)
