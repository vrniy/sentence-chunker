# Chunking Notes

## Boundary model

The splitter uses a small regular expression to cut after terminal punctuation followed by whitespace. This is a heuristic for prose, not a parser. It is deterministic and keeps the implementation auditable.

## Budgeting

Each chunk is assembled from whole sentences until the next sentence would exceed the character budget. When a sentence itself exceeds the budget, the splitter falls back to overlapping character windows.

## Overlap

Overlap is a target rather than a fixed contract. After a chunk is emitted, trailing sentences are copied into the next chunk while their combined length fits the overlap budget. If the copied tail would crowd out the next sentence, the tail is dropped.

## Edge cases

- Empty input returns no chunks.
- Abbreviations and decimals may create false boundaries.
- Long sentences may be cut inside a word.
- Overlap must be smaller than the size limit.

## Testing

The unittest suite covers boundary splitting, budget enforcement, long-sentence windows, validation errors, and JSON CLI output.
