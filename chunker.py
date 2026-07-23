'''Sentence-aware chunking for long text files.'''
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import List, Sequence

_SENTENCE_BREAK = re.compile(r'(?<=[.!?])\s+')


def split_sentences(text: str) -> List[str]:
    '''Return non-empty sentences separated by terminal punctuation.'''
    cleaned = re.sub(r'\s+', ' ', text.strip())
    if not cleaned:
        return []
    parts = _SENTENCE_BREAK.split(cleaned)
    return [part.strip() for part in parts if part.strip()]


def _split_long_sentence(sentence: str, size: int, overlap: int) -> List[str]:
    windows: List[str] = []
    start = 0
    while start < len(sentence):
        end = min(start + size, len(sentence))
        windows.append(sentence[start:end])
        if end >= len(sentence):
            break
        start = end - overlap
    return windows


def _tail_overlap(sentences: Sequence[str], overlap: int) -> List[str]:
    tail: List[str] = []
    used = 0
    for sentence in reversed(sentences):
        addition = len(sentence) + (1 if tail else 0)
        if used + addition > overlap:
            break
        tail.insert(0, sentence)
        used += addition
    return tail


def chunk_text(text: str, size: int = 1200, overlap: int = 150) -> List[str]:
    '''Split text into sentence-aligned chunks with a target overlap.'''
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
            chunks.extend(_split_long_sentence(sentence, size, overlap))
            continue

        separator = 1 if current else 0
        if current_len + separator + len(sentence) <= size:
            current.append(sentence)
            current_len += separator + len(sentence)
            continue

        chunks.append(' '.join(current))
        current = _tail_overlap(current, overlap)
        current_len = len(' '.join(current)) if current else 0
        separator = 1 if current else 0
        if current_len + separator + len(sentence) > size:
            current = []
            current_len = 0
            separator = 0
        current.append(sentence)
        current_len += separator + len(sentence)

    if current:
        chunks.append(' '.join(current))
    return chunks


def format_json_lines(chunks: Sequence[str]) -> str:
    rows = [
        json.dumps({'index': index, 'chars': len(chunk), 'text': chunk}, ensure_ascii=False)
        for index, chunk in enumerate(chunks)
    ]
    return '\n'.join(rows)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='chunker',
        description='Split text into sentence-aligned overlapping chunks.',
    )
    parser.add_argument('path', type=Path, help='input text file')
    parser.add_argument('--size', type=int, default=1200, help='maximum characters per chunk')
    parser.add_argument('--overlap', type=int, default=150, help='target overlap in characters')
    parser.add_argument('--json', action='store_true', help='emit one JSON object per chunk')
    parser.add_argument('--out', type=Path, help='write output to this file')
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        text = args.path.read_text(encoding='utf-8')
        chunks = chunk_text(text, size=args.size, overlap=args.overlap)
    except OSError as exc:
        print(f'chunker: {exc}', file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f'chunker: {exc}', file=sys.stderr)
        return 2

    if args.json:
        output = format_json_lines(chunks)
    else:
        output = '\n\n'.join(chunks)

    if args.out:
        args.out.write_text(output + ('\n' if output else ''), encoding='utf-8')
    elif output:
        print(output)
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
