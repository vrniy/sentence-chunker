'''Sentence-aware chunking for long text files.'''
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from typing import List, Sequence

_SENTENCE_BREAK = re.compile(r'(?<=[.!?])\s+')


def split_sentences(text: str) -> List[str]:
    cleaned = re.sub(r'\s+', ' ', text.strip())
    if not cleaned:
        return []
    return [part.strip() for part in _SENTENCE_BREAK.split(cleaned) if part.strip()]


def chunk_text(text: str, size: int = 1200, overlap: int = 150) -> List[str]:
    if size <= 0:
        raise ValueError('size must be positive')
    if overlap < 0 or overlap >= size:
        raise ValueError('overlap must be in [0, size)')
    sentences = split_sentences(text)
    if not sentences:
        return []
    chunks: List[str] = []
    current: List[str] = []
    current_len = 0
    for sentence in sentences:
        if len(sentence) > size:
            if current:
                chunks.append(' '.join(current))
                current = []
                current_len = 0
            start = 0
            while start < len(sentence):
                end = min(start + size, len(sentence))
                chunks.append(sentence[start:end])
                if end >= len(sentence):
                    break
                start = end - overlap
            continue
        separator = 1 if current else 0
        if current_len + separator + len(sentence) <= size:
            current.append(sentence)
            current_len += separator + len(sentence)
        else:
            chunks.append(' '.join(current))
            current = [sentence]
            current_len = len(sentence)
    if current:
        chunks.append(' '.join(current))
    return chunks


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog='chunker')
    parser.add_argument('path', type=Path)
    parser.add_argument('--size', type=int, default=1200)
    parser.add_argument('--overlap', type=int, default=150)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        text = args.path.read_text(encoding='utf-8')
        chunks = chunk_text(text, size=args.size, overlap=args.overlap)
    except OSError as exc:
        print(f'chunker: {exc}', file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f'chunker: {exc}', file=sys.stderr)
        return 2
    if chunks:
        print('\n\n'.join(chunks))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
