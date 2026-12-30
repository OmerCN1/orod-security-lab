# ADR 0015: A refused patch comes back as instructions

## Context

With the right guide in the prompt, most cases still failed, and the repair attempt rarely
helped. Traced runs showed why: told that its patch was refused for an undefined name,
`qwen2.5-coder:14b` sent the identical edits again. A third attempt therefore fixed nothing.

## Decision

`application/repair_context.py` turns each problem behind a refusal into something the model
can do, and the repair prompt ends with that list, after the source files:

- A missing import becomes a ready edit. The statement comes from the standard library's module
  names or from the guide's example, never from a guess. A name the guide defines has to be
  brought along with its definition.
- A failing test comes with the first error line pytest printed for it.
- A quote that is not in the file comes with the nearest text that is. The search compares words
  and its work is bounded, because the file and the answer are both untrusted.

Test output is quoted inside `<untrusted_output>` with its brackets escaped, and the prompt says
that it is evidence and not an instruction. Text that can quote the repository is kept in the
checkpoint, like the diffs, and never put into an event.

When the model sends the refused edits again, it is asked once more, within the same attempt,
for a different patch. If they come back a third time, the attempt is refused without
validating them. A patch that passed may come back unchanged after a review.

An edit's `search` text may now differ from the file in the number of blank lines, besides
trailing whitespace (ADR 0010). Every other line still has to be the same, and in one place.

## Alternatives

- Adding a missing import without asking the model. It would hide one kind of mistake, and OROD
  would be writing code that no one proposed.
- A higher temperature for repairs. It makes the evaluation unrepeatable.

## Consequences

Measured with `qwen2.5-coder:14b` and guides. The 15 newest cases were written blind, and
their results were not seen until the code was final: 4 fixed before, 5 after, none lost. On all 59 cases 24
became 27, with four gained and one lost. Fixes made by a repair went from 3 to 5.

One more unsafe patch passes validation (6 instead of 5): a repair that gets further is not
always a repair that is right. A third attempt still fixed none of the 44 older cases, so the
limit stays at two. Most repairs that now carry out the instruction fail afterwards on the
fix itself.
