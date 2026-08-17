# sentence-chunker

Sentence Chunk Splitter is a small, dependency-free CLI for preparing long prose for retrieval or annotation pipelines. The splitter prefers terminal punctuation boundaries, then applies a character budget with a configurable overlap so adjacent chunks retain context.

## Motivation

Fixed-width windows cut through sentences and make downstream review noisier. This tool keeps sentence units intact when they fit the budget and falls back to character windows only for sentences longer than the requested size.

## Behavior

- Sentence boundaries are detected after `.`, `!`, or `?` followed by whitespace.
- Chunks are at most `--size` characters unless a single sentence exceeds that limit.
- Overlap is a target, not a hard guarantee: whole trailing sentences are carried forward while they fit.
- Sentences longer than `--size` are split into overlapping character windows.
- Empty input produces no chunks and exits successfully.
- Invalid sizes or overlaps exit with status 2.

## Usage

```sh
python chunker.py notes.txt --size 1200 --overlap 150
```

JSON output for pipeline use:

```sh
python chunker.py notes.txt --size 1200 --overlap 150 --json
```

Each JSON line contains `index`, `chars`, and `text`. Use `--out chunks.txt` to write to a file instead of standard output.

## Caveats

The boundary detector is deliberately simple. Abbreviations such as Dr. and decimal points may be treated as sentence ends. For legal or literary text, inspect the output before indexing. Overlap is measured in characters and may include partial sentences when a single sentence is longer than the size limit.

## Tests

```sh
python -m unittest discover -s tests -v
```
