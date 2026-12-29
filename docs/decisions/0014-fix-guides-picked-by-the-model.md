# ADR 0014: Fix guides are found by rule and picked by the model

## Context

The patch model failed every hard case of the corpus, mostly for lack of library knowledge.
The only retrieved text in OROD was package advisories, which describe dependencies and not
the flagged code, so they had been taken out of the prompt.

## Decision

OROD ships short fix guides (`backend/src/orod/guides`), one per situation, each with its
rules, CWE ids, libraries, official sources and an example. For each code finding that will be
patched, at most ten per run:

1. The guides written for the finding's scanner rule are selected. A Semgrep finding, whose
   rule the library does not know, selects by CWE id instead. A rule comes first because
   Bandit files both `eval` and a shell command under CWE-78.
2. The run's own model sees the finding, the function around the flagged line and the
   situation each guide describes, and names one guide or none. The answer schema only allows
   the offered ids, so repository text can at worst cause a wrong guide.
3. The guide goes into the patch prompt, at most four across all findings, and is shown with
   the finding in the dashboard.

A failed choice falls back to the order of the rule lookup, is reported as a `security` event,
and the model is not asked again in that scan. Guides never add, remove or rank a finding, and
validation does not change. `OROD_GUIDE_RETRIEVAL` selects `off`, `rule` or `model`.

## Alternatives measured

`make eval-retrieval` compares the methods; the numbers are in `docs/evals.md`.

- Embeddings (`nomic-embed-text`), alone, with BM25, or limited to the rule's guides, were no
  better than the plain rule lookup at putting the right guide first. They are fast, but the
  guides of one rule are too much alike for them. They stay in the benchmark only.
- Embeddings followed by the model's choice were not better than the rule lookup followed by
  the same choice, and offered guides for findings that have none.

The plan was to pick the method on the tuning queries. Those favoured rule plus embedding; the
held-out queries did not, and the choice was changed to the model after seeing them. The margin
on the held-out queries is large, but they are no longer an untouched test for this decision.

## Consequences

- On the corpus the fix rate moves from 15 to 16 of 29: hard cases 0 to 2 of 12, basic cases 15
  to 14 of 17, unsafe patches that pass 2 to 1, tokens up by about 60%. That is a small gain
  from one repeated run, not proof.
- A guide may name a package the repository does not have (`argon2` for passwords), although
  the model may not add dependencies. Such a patch fails validation.
- One more model call, about two seconds, per finding to be patched.
- No vector store for guides. With hundreds of guides per rule, a similarity search before the
  model's choice would be worth measuring again.
- The guides are maintained text. A test checks that each is complete and that its example no
  longer triggers the rule it fixes; whether the advice is right still needs a reader.
