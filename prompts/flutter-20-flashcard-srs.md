---
id: flutter-20-flashcard-srs
title: RecallDeck Spaced-Repetition Flashcards
category: flutter
skill: game-state
difficulty: medium
expected_file: main.dart
code_lang: dart
---

I want a clean spaced-repetition study app called RecallDeck loaded with these 6 CS flashcards:
- `CAP Theorem` (`Databases`): A distributed store can guarantee at most two of Consistency, Availability, and Partition Tolerance simultaneously.
- `B-Tree vs LSM-Tree` (`Databases`): B-Trees optimize in-place random reads with balanced pages; LSM-Trees batch sequential writes to disk and merge them via compaction.
- `MVCC` (`Databases`): Multi-Version Concurrency Control keeps row version snapshots so readers never block writers and writers never block readers.
- `Consistent Hashing` (`Networking`): Maps nodes and keys onto a ring so adding or removing a node only remaps roughly K/N keys instead of reshuffling everything.
- `HTTP/3 QUIC` (`Networking`): Replaces TCP with multiplexed UDP streams, eliminating head-of-line blocking and cutting handshakes to 0-RTT or 1-RTT.
- `Bloom Filter` (`Networking`): Compact bit-array probabilistic structure that guarantees zero false negatives while checking set membership in O(k) time.

Start on card `1 / 6` showing the prompt side of `CAP Theorem`, with `Mastered: 0` and `Review: 0` counters. Tapping the card or pressing `Show Answer` flips or reveals the explanation along with three rating buttons: `Again` (increments `Review`), `Good` (increments `Mastered`), and `Easy` (increments `Mastered`), each advancing to the next card. Add filter chips for `All`, `Databases`, and `Networking` so I can drill one topic at a time and reset the progress index to that subset. Go with whatever card design feels calm and focused.

Put everything in one self-contained main.dart using Flutter Material 3 with no third-party packages, no network images, and no background Timer.periodic on load, starting with void main() => runApp(const BenchApp()); (and working cleanly on both phone and tablet), inside a single `` ```dart `` code block.
