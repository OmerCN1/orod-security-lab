+++
id = "secure-random-systemrandom-shuffle-sample"
title = "Use secrets.SystemRandom for secure shuffle, sample, and randint"
cwe_ids = ["CWE-330"]
rule_ids = ["B311"]
libraries = []
sources = ["https://docs.python.org/3/library/secrets.html#random-numbers"]
version = "Python 3.6+"
+++
When: Code calls `random.shuffle`, `random.sample`, or `random.randint` for security-sensitive operations where top-level `secrets` functions do not offer a direct equivalent.
Fix: Instantiate `secrets.SystemRandom()`, which provides the full `Random` API backed by the OS cryptographic random source (`os.urandom`), and call `shuffle()`, `sample()`, or `randint()` on that instance. Removing `random` module calls also clears B311.
Avoid: Continuing to use module-level `random.shuffle()` or `random.sample()` with a manual seed, which still uses the predictable Mersenne Twister generator.
```python
import secrets

rng = secrets.SystemRandom()

def deal_codes(pool: list[str], count: int) -> list[str]:
    selected = rng.sample(pool, count)
    rng.shuffle(selected)
    return selected
```
