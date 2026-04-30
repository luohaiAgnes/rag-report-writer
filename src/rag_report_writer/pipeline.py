from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .config import PipelineConfig
from .document_store import KnowledgeBase, RetrievedChunk
from .generator import DraftPackage, LocalDraftGenerator
from .prompts import PromptLibrary
from .style import get_style_guide


@dataclass(frozen=True)
class ReportRequest:
    topic: str
    industry: str
    style: str = "professional"
    target_words: int = 1200
    must_cover: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class ReportResult:
    request: ReportRequest
    retrieved: list[RetrievedChunk]
    prompt: str
    draft_package: DraftPackage


class ReportPipeline:
    def __init__(self, config: PipelineConfig | None = None):
        self.config = config or PipelineConfig()
        self.knowledge_base = KnowledgeBase(
            self.config.knowledge_base_dir,
            chunk_size=self.config.chunk_size,
            chunk_overlap=self.config.chunk_overlap,
        )
        self.prompts = PromptLibrary(self.config.prompt_dir)
        self.generator = LocalDraftGenerator()

    def run(self, request: ReportRequest) -> ReportResult:
        style_guide = get_style_guide(request.style)
        query = " ".join([request.topic, request.industry, *request.must_cover])
        retrieved = self.knowledge_base.search(query, top_k=self.config.top_k)
        context = self._format_context(retrieved)
        prompt = self.prompts.render(
            "research_report_zh.md",
            topic=request.topic,
            industry=request.industry,
            style_name=style_guide.name,
            style_tone=style_guide.tone,
            must_cover="、".join(request.must_cover) or "无指定要点",
            target_words=request.target_words,
            context=context,
        )
        draft_package = self.generator.generate(
            topic=request.topic,
            industry=request.industry,
            style_guide=style_guide,
            retrieved=retrieved,
            must_cover=request.must_cover,
            target_words=request.target_words,
        )
        return ReportResult(request=request, retrieved=retrieved, prompt=prompt, draft_package=draft_package)

    def save(self, result: ReportResult, output_dir: Path | None = None) -> Path:
        output_dir = output_dir or self.config.output_dir
        output_dir.mkdir(parents=True, exist_ok=True)
        safe_topic = "".join(ch if ch.isalnum() else "_" for ch in result.request.topic)[:40]
        path = output_dir / f"{safe_topic}.md"
        citations = "\n".join(f"- {source}" for source in result.draft_package.citations)
        path.write_text(
            "\n\n".join(
                [
                    f"# {result.request.topic}",
                    "## 检索证据",
                    citations or "- 未检索到证据",
                    result.draft_package.draft,
                    result.draft_package.review,
                    "## 生成 Prompt",
                    "```text\n" + result.prompt + "\n```",
                ]
            ),
            encoding="utf-8",
        )
        return path

    @staticmethod
    def _format_context(retrieved: list[RetrievedChunk]) -> str:
        if not retrieved:
            return "未检索到高相关知识片段。"
        return "\n".join(
            f"[{idx}] 来源：{item.chunk.source}；标题：{item.chunk.title}；相关度：{item.score:.2f}\n{item.chunk.content}"
            for idx, item in enumerate(retrieved, start=1)
        )
