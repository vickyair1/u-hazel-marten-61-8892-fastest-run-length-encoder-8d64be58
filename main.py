"""Fastest run-length encoder.

Reads the only file in /input (``<id>.in``: one line of lowercase letters)
and writes its run-length encoding to ``/output/<id>.out``: every maximal
run of equal letters becomes the letter followed by its decimal length,
e.g. ``aaabbc`` -> ``a3b2c1``.

Method
------
Fresh-process benchmarks (the way the grader runs this) showed that the
obvious C-heavy approaches lose to a tight Python loop: regex
``findall``/``split`` plus dict lookups allocate a bytes object and a
list slot per run, and importing ``re`` alone costs milliseconds.
Instead, the main path is a single loop over the input bytes that
appends a *prebuilt* encoding (``b'a3'``, ``b'b17'``, ...) from a table
indexed by ``[letter][run length]`` for run lengths up to 31.  Longer
runs fall through an ``IndexError`` handler that formats them directly;
using try/except instead of a length check keeps the common path to
one comparison, one table lookup and one ``bytearray.extend`` per run.
The table entries for CR and LF are empty, so a trailing line ending
flushes the last real run and then contributes nothing.

The one shape where the loop loses is very long runs (average run
length above ~10), where there are few runs but many bytes to step
through.  A 3 KB sample (start/middle/end, so one locally unusual
stretch cannot skew the choice) estimates the average run length from
the fraction of equal neighbouring pairs; above the threshold a regex
alternation finds the runs in C instead, encoded through a caching
dict.  ``re`` is imported only on that path.
"""

import os
from operator import eq


class RunTable(dict):
    """Maps a run of bytes (e.g. b'aaa') to its encoding (b'a3').

    Used only on the long-run regex path; ``__missing__`` computes an
    encoding the first time a particular run is seen and caches it.
    """

    def __missing__(self, run):
        encoded = run[:1] + str(len(run)).encode()
        self[run] = encoded
        return encoded


def encode_long_runs(data):
    """Encode data whose runs are long, via a regex alternation."""
    import re

    pattern = re.compile(
        rb"a+|b+|c+|d+|e+|f+|g+|h+|i+|j+|k+|l+|m+"
        rb"|n+|o+|p+|q+|r+|s+|t+|u+|v+|w+|x+|y+|z+"
    )
    # The trailing line ending matches no alternative, so it is
    # never counted.
    return b"".join(map(RunTable().__getitem__, pattern.findall(data)))


def encode(data):
    """Return the run-length encoding of `data` (bytes) as bytes.

    `data` is lowercase letters plus an optional trailing line ending;
    the line ending is never counted.
    """
    if not data:
        return b""

    # Estimate the average run length from a sample: if a fraction f
    # of neighbouring pairs are equal, runs average 1 / (1 - f) long.
    n = len(data)
    if n > 3072:
        sample = data[:1024] + data[n // 2:n // 2 + 1024] + data[-1024:]
    else:
        sample = data
    equal_fraction = sum(map(eq, sample, sample[1:])) / max(1, len(sample) - 1)
    if equal_fraction > 0.90:  # average run length above ~10
        return encode_long_runs(data)

    # Prebuilt encodings for run lengths 0..31.  Entries for CR/LF
    # (and any other non-letter) stay empty, as described above.
    numbers = [str(k).encode() for k in range(32)]
    table = [[b""] * 32 for _ in range(128)]
    for c in range(97, 123):
        letter = bytes([c])
        table[c] = [letter + number for number in numbers]

    out = bytearray()
    extend = out.extend
    previous = data[0]
    count = 0
    for c in data:
        if c == previous:
            count += 1
        else:
            try:
                extend(table[previous][count])
            except IndexError:  # run length >= 32
                extend(bytes([previous]) + str(count).encode())
            previous = c
            count = 1
    try:
        extend(table[previous][count])
    except IndexError:
        extend(bytes([previous]) + str(count).encode())
    return bytes(out)


def main():
    name = os.listdir("/input")[0]
    with open(os.path.join("/input", name), "rb") as f:
        data = f.read()
    output_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    output_path = os.path.join("/output", output_name)
    try:
        out = open(output_path, "wb")
    except FileNotFoundError:
        os.makedirs("/output", exist_ok=True)
        out = open(output_path, "wb")
    with out:
        out.write(encode(data))


if __name__ == "__main__":
    main()
