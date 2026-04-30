from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class StyleGuide:
    name: str
    tone: str
    structure: list[str]
    sentence_rule: str
    risk_rule: str


STYLE_GUIDES: dict[str, StyleGuide] = {
    "professional": StyleGuide(
        name="专业稳健",
        tone="客观、克制、避免夸张结论，强调事实依据和边界条件。",
        structure=["核心观点", "行业背景", "关键驱动", "风险提示"],
        sentence_rule="句式保持中等长度，结论需给出依据。",
        risk_rule="至少包含一条需求、政策、竞争或技术路径风险。",
    ),
    "briefing": StyleGuide(
        name="投研简报",
        tone="结论前置、短句表达、适合快速阅读。",
        structure=["一句话结论", "主要依据", "后续观察", "风险提示"],
        sentence_rule="多使用短句和列表，避免长段落。",
        risk_rule="风险提示保持简洁明确。",
    ),
    "deep_report": StyleGuide(
        name="深度研报",
        tone="结构完整、逻辑链条清晰，兼顾产业趋势和商业落地。",
        structure=["摘要", "产业趋势", "竞争格局", "落地路径", "投资与经营启示", "风险提示"],
        sentence_rule="允许较完整的分析段落，但每段只承载一个判断。",
        risk_rule="风险提示需覆盖数据质量、市场波动和执行不确定性。",
    ),
}


def get_style_guide(style: str) -> StyleGuide:
    try:
        return STYLE_GUIDES[style]
    except KeyError as exc:
        supported = ", ".join(sorted(STYLE_GUIDES))
        raise ValueError(f"Unsupported style '{style}'. Supported styles: {supported}") from exc
