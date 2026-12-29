"""Counts how often each word occurs in an uploaded text file."""

import subprocess


def word_counts(path: str) -> dict[str, int]:
    result = subprocess.run(
        ["/bin/sh", "-c", f"cat {path} | tr -s ' ' '\\n' | sort | uniq -c"],
        capture_output=True,
        text=True,
        check=True,
    )
    counts = {}
    for line in result.stdout.splitlines():
        count, word = line.split()
        counts[word] = int(count)
    return counts
