from __future__ import annotations

from dataclasses import dataclass

from .document_store import RetrievedChunk
from .style import StyleGuide


@dataclass(frozen=True)
class DraftPackage:
    draft: str
    review: str
    citations: list[str]


class LocalDraftGenerator:
    """Deterministic generator for demos and tests.

    Production deployments can replace this class with an LLM client that
    sends the rendered prompts to OpenAI, a private model, or a local model.
    """

    def generate(
        self,
        topic: str,
        industry: str,
        style_guide: StyleGuide,
        retrieved: list[RetrievedChunk],
        must_cover: list[str],
        target_words: int,
    ) -> DraftPackage:
        evidence = self._summarize_evidence(retrieved)
        citations = [f"{item.chunk.source}::{item.chunk.title}" for item in retrieved]
        sections = []

        for section in style_guide.structure:
            sections.append(self._build_section(section, topic, industry, evidence, must_cover, style_guide))

        draft = "\n\n".join(sections)
        review = self._review(draft, retrieved, must_cover, target_words, style_guide)
        return DraftPackage(draft=draft, review=review, citations=citations)

    def _build_section(
        self,
        section: str,
        topic: str,
        industry: str,
        evidence: list[str],
        must_cover: list[str],
        style_guide: StyleGuide,
    ) -> str:
        evidence_text = "；".join(evidence[:3]) if evidence else "当前知识库证据不足，需要补充行业材料"
        cover_text = "、".join(must_cover) if must_cover else "市场空间、商业模式、风险边界"
        return (
            f"## {section}\n"
            f"围绕“{topic}”，{industry}领域的初步判断是：该方向已经具备可跟踪的产业基础，"
            f"但结论需要绑定可验证证据。知识库显示，{evidence_text}。"
            f"本节重点覆盖{cover_text}，写作上遵循{style_guide.name}风格，{style_guide.sentence_rule}"
        )

    def _summarize_evidence(self, retrieved: list[RetrievedChunk]) -> list[str]:
        summaries = []
        for item in retrieved:
            content = item.chunk.content.replace("#", "").strip()
            snippet = content[:120].rstrip("，。；; ")
            summaries.append(f"{item.chunk.title}指出：{snippet}")
        return summaries

    def _review(
        self,
        draft: str,
        retrieved: list[RetrievedChunk],
        must_cover: list[str],
        target_words: int,
        style_guide: StyleGuide,
    ) -> str:
        covered = [item for item in must_cover if item in draft]
        evidence_status = "通过" if retrieved else "需补充证据"
        coverage_status = "通过" if len(covered) == len(must_cover) else "需人工复核"
        word_gap = abs(len(draft) - target_words)
        length_status = "接近目标" if word_gap <= max(200, target_words * 0.35) else "偏离目标"
        return (
            "## 草稿质检\n"
            f"- 证据引用：{evidence_status}，共检索到 {len(retrieved)} 个片段。\n"
            f"- 要点覆盖：{coverage_status}，已覆盖 {len(covered)}/{len(must_cover)} 个指定要点。\n"
            f"- 篇幅控制：{length_status}，当前字符数约 {len(draft)}，目标约 {target_words}。\n"
            f"- 风格一致性：按“{style_guide.name}”生成，需在人工编辑阶段继续压实数据与案例。\n"
            f"- 风险提示：{style_guide.risk_rule}"
        )
