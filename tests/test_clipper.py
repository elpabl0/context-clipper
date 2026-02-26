from context_clipper import clip_text


SAMPLE = """# Title\n\nIntro paragraph here.\n\n## Section A\n\nSome content in section A.\n\n```python\nprint('hello')\n```
\n## Section B\n\nMore words in section B that should be clipped.\n\nFooter line.\n"""


def test_keep_top_bottom():
    out = clip_text(SAMPLE, tokens=10, keep_top=1, keep_bottom=1)
    assert out.splitlines()[0].startswith("# Title")
    assert out.splitlines()[-1].startswith("Footer")


def test_code_block_not_truncated():
    out = clip_text(SAMPLE, tokens=20)
    # If code block present, both fences should be present
    if "```python" in out:
        assert "```" in out.split("```python")[1]


def test_heading_paragraph_kept_together():
    out = clip_text(SAMPLE, tokens=25)
    if "## Section A" in out:
        assert "Some content in section A" in out
