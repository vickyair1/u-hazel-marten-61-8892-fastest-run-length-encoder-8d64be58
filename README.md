# Fastest Run-Length Encoder

[![make.fun · u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![rank](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/vickyair1/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/rank.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![reward](https://make.fun/badge/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/vickyair1/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58/reward.svg)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58?utm_source=github&utm_medium=readme&utm_campaign=u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)

Bounty: https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58

`main.py` reads the only file in `/input` (`<id>.in`, one line of
lowercase letters) and writes its run-length encoding to
`/output/<id>.out`: every maximal run of equal letters becomes the
letter followed by its decimal length, with no separators
(`aaabbc` -> `a3b2c1`). The trailing line ending is never counted.
Python 3 standard library only, no network.

## Method

Fresh-process benchmarks (the way the grader runs the program) showed
that the obvious C-heavy approaches lose to a tight Python loop: regex
`findall`/`split` plus dict lookups allocate a bytes object and a list
slot per run, and importing `re` alone costs milliseconds. So the main
path is a single loop over the input bytes that appends a *prebuilt*
encoding (`b'a3'`, `b'b17'`, ...) from a table indexed by
`[letter][run length]` for run lengths up to 31. Longer runs fall
through an `IndexError` handler that formats them directly; using
try/except instead of a length check keeps the common path to one
comparison, one table lookup and one `bytearray.extend` per run. The
table entries for CR and LF are empty, so a trailing line ending
flushes the last real run and then contributes nothing.

The one shape where the loop loses is very long runs (average run
length above ~10), where there are few runs but many bytes to step
through. A 3 KB sample (start/middle/end) estimates the average run
length from the fraction of equal neighbouring pairs; above the
threshold a regex alternation (`a+|b+|...|z+`) finds the runs in C
instead, encoded through a caching dict. `re` is imported only on
that path.

## Local benchmarks

Simulated f01-f10-style inputs generated from the bounty spec (seeded),
full process (`python3 -P -s main.py`, Python 3.12.3 locally), 12
interleaved repetitions per program, trimmed mean, wall time net of an
empty-program startup control (~27 ms on this machine):

| test | this entry | reference (`itertools.groupby`) |
|------|-----------:|--------------------------------:|
| f01 single letter | 2.7 ms | 0.4 ms |
| f02 900k same letter | 10.1 ms | 19.9 ms |
| f03 205k alternating | 15.9 ms | 83.4 ms |
| f04 200k alphabet repeat | 15.5 ms | 81.2 ms |
| f05 378k random a/b | 24.7 ms | 83.1 ms |
| f06 212k random a-z | 19.8 ms | 88.6 ms |
| f07 900k short + long runs | 42.4 ms | 93.5 ms |
| f08 900k digit-boundary runs | 42.0 ms | 88.3 ms |
| f09 705k over a/b/c | 33.7 ms | 85.3 ms |
| f10 393k over x/y/z | 25.2 ms | 83.9 ms |
| **total** | **232 ms** | **708 ms** |

About 3x faster than the reference in total net time, and faster on
every test except the single-letter f01, where both are startup noise.
