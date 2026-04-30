from rag_report_writer.pipeline import ReportPipeline, ReportRequest


def test_pipeline_generates_draft_with_review():
    pipeline = ReportPipeline()
    result = pipeline.run(
        ReportRequest(
            topic="生成式 AI 在研报内容生产中的应用",
            industry="人工智能",
            style="deep_report",
            must_cover=["RAG", "风格控制"],
        )
    )
    assert result.retrieved
    assert "## 草稿质检" in result.draft_package.review
    assert "生成式 AI" in result.draft_package.draft
