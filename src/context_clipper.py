from __future__ import annotations

import argparse
import re
from dataclasses import dataclass
from typing import List

WORD_RE = re.compile(r"\b\w+\b")


@dataclass
class Block:
    kind: str
    lines: List[str]

    def word_count(self) -> int:
        return len(WORD_RE.findall(" ".join(self.lines)))


HEADING_RE = re.compile(r"^#{1,6}\s+")


def parse_blocks(lines: List[str]) -> List[Block]:
    blocks: List[Block] = []
    buf: List[str] = []
    in_code = False

    def flush_paragraph():
        nonlocal buf
        if buf:
            blocks.append(Block("paragraph", buf))
            buf = []

    i = 0
    while i < len(lines):
        line = lines[i]
        if in_code:
            buf.append(line)
            if line.strip().startswith("```"):
                blocks.append(Block("code", buf))
                buf = []
                in_code = False
            i += 1
            continue

        if line.strip().startswith("```"):
            flush_paragraph()
            in_code = True
            buf = [line]
            i += 1
            continue

        if line.strip() == "":
            flush_paragraph()
            blocks.append(Block("blank", [line]))
            i += 1
            continue

        if HEADING_RE.match(line):
            flush_paragraph()
            blocks.append(Block("heading", [line]))
            i += 1
            continue

        buf.append(line)
        i += 1

    flush_paragraph()

    # If code block was unterminated, keep as paragraph-ish code
    if in_code and buf:
        blocks.append(Block("code", buf))

    return merge_heading_paragraphs(blocks)


def merge_heading_paragraphs(blocks: List[Block]) -> List[Block]:
    merged: List[Block] = []
    i = 0
    while i < len(blocks):
        block = blocks[i]
        if block.kind == "heading" and i + 1 < len(blocks):
            nxt = blocks[i + 1]
            if nxt.kind == "paragraph":
                merged.append(Block("heading_paragraph", block.lines + ["\n"] + nxt.lines))
                i += 2
                continue
        merged.append(block)
        i += 1
    return merged


def clip_text(
    text: str,
    tokens: int,
    keep_top: int = 0,
    keep_bottom: int = 0,
) -> str:
    lines = text.splitlines(keepends=True)

    top_lines = lines[:keep_top] if keep_top > 0 else []
    bottom_lines = lines[-keep_bottom:] if keep_bottom > 0 else []

    middle_start = keep_top
    middle_end = len(lines) - keep_bottom if keep_bottom > 0 else len(lines)
    middle_lines = lines[middle_start:middle_end]

    budget_words = max(0, int(tokens * 0.75))
    used_words = len(WORD_RE.findall(" ".join(top_lines + bottom_lines)))
    remaining_words = max(0, budget_words - used_words)

    blocks = parse_blocks(middle_lines)
    selected = select_blocks(blocks, remaining_words)

    output_lines: List[str] = []
    output_lines.extend(top_lines)
    for keep, block in zip(selected, blocks):
        if keep:
            output_lines.extend(block.lines)
    output_lines.extend(bottom_lines)

    return "".join(output_lines)


def select_blocks(blocks: List[Block], remaining_words: int) -> List[bool]:
    selected = [False] * len(blocks)
    left = 0
    right = len(blocks) - 1
    take_left = True

    while left <= right:
        idx = left if take_left else right
        block = blocks[idx]
        block_words = block.word_count()

        if block_words <= remaining_words:
            selected[idx] = True
            remaining_words -= block_words
        # If the block is too large, skip it (especially code blocks)

        if idx == left:
            left += 1
        else:
            right -= 1

        take_left = not take_left

        if remaining_words <= 0:
            break

    return selected


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Clip markdown/text to a token budget")
    parser.add_argument("input", help="Input markdown/text file")
    parser.add_argument("--tokens", type=int, required=True, help="Target token budget")
    parser.add_argument("--output", help="Output file (defaults to stdout)")
    parser.add_argument("--keep-top", type=int, default=0, help="Keep top N lines")
    parser.add_argument("--keep-bottom", type=int, default=0, help="Keep bottom N lines")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        text = f.read()

    clipped = clip_text(text, tokens=args.tokens, keep_top=args.keep_top, keep_bottom=args.keep_bottom)

    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(clipped)
    else:
        print(clipped, end="")


if __name__ == "__main__":
    main()
