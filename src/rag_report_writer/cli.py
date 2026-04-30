from __future__ import annotations

import argparse
import json
from pathlib import Path

from .pipeline import ReportPipeline, ReportRequest


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run the RAG research report drafting pipeline.")
    parser.add_argument("--request", type=Path, help="Path to a JSON request file.")
    parser.add_argument("--topic", help="Report topic.")
    parser.add_argument("--industry", default="通用行业", help="Industry domain.")
    parser.add_argument("--style", default="professional", help="professional, briefing, or deep_report.")
    parser.add_argument("--target-words", type=int, default=1200, help="Target draft length.")
    parser.add_argument("--must-cover", nargs="*", default=[], help="Required points to cover.")
    parser.add_argument("--output-dir", type=Path, help="Output directory.")
    return parser.parse_args()


def load_request(args: argparse.Namespace) -> ReportRequest:
    if args.request:
        data = json.loads(args.request.read_text(encoding="utf-8"))
        return ReportRequest(
            topic=data["topic"],
            industry=data.get("industry", "通用行业"),
            style=data.get("style", "professional"),
            target_words=int(data.get("target_words", 1200)),
            must_cover=list(data.get("must_cover", [])),
        )

    if not args.topic:
        raise SystemExit("--topic is required when --request is not provided.")
    return ReportRequest(
        topic=args.topic,
        industry=args.industry,
        style=args.style,
        target_words=args.target_words,
        must_cover=args.must_cover,
    )


def main() -> None:
    args = parse_args()
    request = load_request(args)
    pipeline = ReportPipeline()
    result = pipeline.run(request)
    output_path = pipeline.save(result, args.output_dir)
    print(f"Report draft written to: {output_path}")


if __name__ == "__main__":
    main()
