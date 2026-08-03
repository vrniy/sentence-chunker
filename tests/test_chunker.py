import json
import tempfile
import unittest
from pathlib import Path

import chunker


class SentenceSplitTest(unittest.TestCase):
    def test_terminal_punctuation(self):
        text = 'First sentence. Second sentence! Third?'
        self.assertEqual(
            chunker.split_sentences(text),
            ['First sentence.', 'Second sentence!', 'Third?'],
        )

    def test_empty_text(self):
        self.assertEqual(chunker.split_sentences('   \n\t '), [])
        self.assertEqual(chunker.chunk_text(''), [])


class ChunkTextTest(unittest.TestCase):
    def test_size_budget(self):
        text = 'Alpha one. Beta two. Gamma three. Delta four. Epsilon five.'
        chunks = chunker.chunk_text(text, size=30, overlap=8)
        self.assertGreater(len(chunks), 1)
        self.assertTrue(all(len(chunk) <= 30 for chunk in chunks))

    def test_overlap_carries_tail_sentence(self):
        text = 'One short. Two short. Three short. Four short.'
        chunks = chunker.chunk_text(text, size=24, overlap=12)
        self.assertIn('Two short.', chunks[0])
        self.assertIn('Two short.', chunks[1])

    def test_long_sentence_windows(self):
        text = 'x' * 25
        chunks = chunker.chunk_text(text, size=10, overlap=2)
        self.assertEqual(chunks, ['x' * 10, 'x' * 10, 'x' * 9])

    def test_rejects_bad_overlap(self):
        with self.assertRaises(ValueError):
            chunker.chunk_text('Some text.', size=10, overlap=10)
        with self.assertRaises(ValueError):
            chunker.chunk_text('Some text.', size=0, overlap=0)


class CliTest(unittest.TestCase):
    def test_json_output_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / 'notes.txt'
            target = Path(tmp) / 'chunks.jsonl'
            source.write_text('First sentence. Second sentence.', encoding='utf-8')
            code = chunker.main([
                str(source),
                '--size', '20',
                '--overlap', '5',
                '--json',
                '--out', str(target),
            ])
            self.assertEqual(code, 0)
            rows = [json.loads(line) for line in target.read_text(encoding='utf-8').splitlines()]
            self.assertEqual(rows[0]['index'], 0)
            self.assertTrue(all('text' in row for row in rows))


if __name__ == '__main__':
    unittest.main()
