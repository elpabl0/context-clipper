# context-clipper

Clip markdown/text files to a target token budget while preserving structure (headings + paragraphs, code blocks, etc.). Useful for preparing prompt context.

## Install

```bash
pip install -e .
```

## Usage

```bash
context-clipper docs.md --tokens 800
context-clipper docs.md --tokens 800 --output clipped.md
context-clipper docs.md --tokens 800 --keep-top 5 --keep-bottom 10
```

- **Token budget** is approximated by word count (`1 token ≈ 0.75 words`).
- `--keep-top` / `--keep-bottom` preserve a fixed number of lines at the start/end.

## Algorithm (short version)

1. Split the file into **blocks**: headings, paragraphs, code blocks, and blank lines.
2. Merge headings with the *immediately following paragraph* so they stay together.
3. Reserve the top/bottom lines if requested and subtract their word count from the budget.
4. From the remaining middle blocks, keep content from the **outside in** (start + end)
   until the budget is used. Oversize blocks are skipped rather than truncated.
5. Reassemble the kept blocks in original order.

## Tests

```bash
pytest
```
