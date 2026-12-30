# Project Status

## Current Phase

Phase 9 — Agent-centred dashboard

## Completed

- Repairs as instructions (ADR 0015). A refused patch comes back to the model as a list of
  things to do: a ready edit for a missing import, the error line of a failing test, the nearest
  text for an inexact quote. A repeated patch is asked for once more and then refused. A quote
  may differ in the number of blank lines. With guides, 27 of 59 cases instead of 24; on 15 new
  cases, whose results were not seen until the code was final, 5 instead of 4. Unsafe patches that pass: 6 instead of 5.

- Applying the guides (follow-up to Phase 3). Fifteen new hard cases, written blind to OROD and
  its guides, confirm the gain from the guides: 1 to 4 of 15. The two changes meant to raise it
  did not: a third patch attempt fixed none of 44 cases, so `OROD_MAX_PATCH_ATTEMPTS` exists but
  stays at 2; leaving out guides for libraries the repository lacks changed no fix and is kept
  because such a patch cannot run. In the two failing cases that were traced: told that its patch was refused
  for an undefined name, `qwen2.5-coder:14b` sends the identical edit again.
- A model that declines after an unusable answer is no longer asked again.

- Fix guides (ADR 0014, Phase 3 of the plan below). 58 guides, written blind to the corpus, are
  found by scanner rule; the run's model picks the one that fits the flagged function, and it
  goes into the patch prompt and the dashboard. `make eval-retrieval` compares six methods on
  71 labelled findings: right guide first 44/57 by rule, 40/57 by embedding, 54/57 when the
  model picks, so embeddings stayed out of the product. `--guides` compares the fix rate:
  15/29 without guides, 16/29 with them (hard 0 to 2 of 12, basic 15 to 14 of 17, unsafe
  patches that pass 2 to 1). A small gain, repeated once with identical outcomes.
- An Ollama answer is limited to `OROD_OLLAMA_MAX_OUTPUT_TOKENS` (2048). A model repeating
  itself now fails the attempt, with the reason in the repair prompt, instead of running into
  the call timeout.
- Bandit works on repositories with more than 50 Python files. It drew a progress bar on
  stdout in front of its JSON there, so every such scan was reported as failed.

- Hard evaluation cases (Phase 2 of the plan below). Twelve cases whose fix needs knowledge
  of the library, each with a hidden attack test that runs after the run has ended, a real
  fix and, for eleven, a cosmetic fix that silences the scanner. All eleven cosmetic fixes
  pass OROD's own validation; only the attack test exposes them. The report gained `Hard
  cases` and `Validated but unsafe`, and marks results from uncommitted backend code.
  Published without retrieval: `qwen2.5-coder:14b` 15/17 basic, 0/12 hard, 2 validated but
  unsafe (`password-hash-md5`, `tls-legacy-context`).

- Model outage recovery (ADR 0013, Phase 1 of the plan below). A model that does not answer
  is asked again with a growing pause, then `OROD_FALLBACK_MODEL` takes over; the patch
  records which model wrote it. When nothing answers, the run keeps its findings, skips
  validation and offers a `retry` decision that needs no new scan. The dashboard shows each
  step, and the services list shows the fallback model.

- Model-call groundwork (Phase 0 of
  `docs/plans/2026-12-29-rag-ve-dayaniklilik-yol-haritasi.md`).
  Ollama calls now state their context window (`OROD_OLLAMA_NUM_CTX`, 16384); without it
  Ollama chose 4096 tokens on this machine. `OROD_LLM_TIMEOUT_SECONDS` now bounds the
  whole Ollama call, not only Anthropic's. An answer outside the edit schema uses the
  repair attempt instead of ending as "no patch" and counts as a failed call; a refusal is
  still final. A rejected attempt emits `agent_completed`. Package advisories are no longer
  put in the patch prompt. Every `fix` case in the corpus now has a regression test, and a
  unit test requires it.

- Dashboard redesigned as a signal-box line diagram. The five agents are stations and the
  draft pull request is the last stop, barred in red while validation blocks the patch and
  in amber while it waits for approval. Patches sent back by the Validator or the reviewer
  are drawn as return arcs. Colour is reserved for state. The home page now explains the
  pipeline and holds the scan form; light and dark themes follow the system or a manual
  choice; the layout works down to 375px. Fonts are bundled, so the browser makes no
  outside requests.
- README rewritten in detail around the pipeline, with a recorded walkthrough
  (`docs/media/orod-demo.webp`, sample data). Two claims were corrected against the code:
  Ruff is a validation check, not a scanner, and OSV lookups and Semgrep rules use the network.
  Recording it exposed two wrong sentences, both fixed: a retry after a failed validation
  claimed the diff would not apply, and the heading read "The Security is working".
- Findings show the flagged source lines, remediation, CWE and the advisories retrieved
  from Chroma (labelled as context, not as a verdict), grouped by who handles them.
- Dashboard fixes found on the way: the diff of a published run was empty, because after
  the commit `HEAD` already contains the patch (the base is now rebuilt from the stored
  diff, and only when it matches exactly); a replay showed the reviewer's decision before
  it was made; a run that failed or was stopped mid-step kept its "asking the model"
  message; a repaired patch was described as "first time".

- A repair after a combined code and dependency patch no longer fails every time. The
  repair prompt showed the model the whole previous diff, including the pin change OROD
  makes itself; the model edited `requirements.txt`, which it was not given, and each
  repair was rejected. The prompt now shows only the diff sections of the files the model
  may edit (`orod.domain.diffs.split_by_file`). Found on the first live GitHub run; the
  corpus has no case combining both, so the eval could not catch it.
- First live end-to-end run since dependency remediation, against the private sandbox
  `OmerCN1/orod-sandbox` (`eval` in `app.py`, `PyYAML==5.3.1`): live OSV found both
  advisories with fixed version 5.4, the scan ran on the filtered copy, attempt 1 was
  refused (the model left out `import ast`), the repair passed Docker validation with
  tests run, and the approved patch opened draft PR #1 whose diff equals the validated
  diff byte for byte; `main` was untouched.

- External Bandit and Semgrep scans read a filtered copy of the workspace (ADR 0006
  addendum). `RepositoryFiles.copy_to` now builds both container validation input and
  scanner input; the copy sits beside the run workspace and is removed after the scan.
  Run directly on the workspace, Bandit reported a file symlinked from outside it, a
  hidden directory, `venv/` and an oversized file; now only accepted files are scanned,
  and a repository's `.semgrepignore` no longer reaches Semgrep. A repository beyond the
  copy limits fails the scan (incomplete) instead of being scanned in part.

- Deterministic dependency remediation (ADR 0012). OSV findings carry the matched
  dependency and the advisory's fixed releases; one is selected only when a fixed release
  above the pin exists, the pin is in a root `requirements*.txt` or `pyproject.toml`, and
  the initial lookup was complete. The developer moves every exact pin of the package to
  the smallest version clearing all of its selected advisories and appends that diff to
  the code patch; the patch provider sees code findings only. The residual check includes
  OSV again, and the post-patch lookup decides whether the new version is clear.
- The corpus gained `vulnerable-dependency` (PyYAML 5.3.1, GHSA-8q59-q68h-6hv4). Its OSV
  responses are recorded in `osv.json` by `python -m evals record-osv` and replayed
  through the real adapter via a transport passed to `create_app`; an unrecorded query
  fails closed. The harness's own rescan now covers OSV. Published: baseline auto-fix
  1/16 -> 2/17, `qwen2.5-coder:14b` 14/16 -> 15/17, every other case unchanged, tokens
  unchanged (the dependency fix uses no model). Dashboard finding cards show the pinned
  version and its fixed releases.

- The post-patch rescan uses only the scanners that completed the initial scan (ADR 0009
  addendum). A scanner that failed initially used to fail validation again (a repository
  scanned with Semgrep offline could never pass) or, once it worked, report all of its
  findings as introduced. Skipped scanners are named in a passing validation summary; a
  scanner that worked initially and fails afterwards still fails validation. After an
  incomplete initial OSV lookup, changed manifests fail validation instead of being
  compared with a partial baseline. Three of the five new tests fail against the previous
  builder; the deterministic baseline is unchanged.

- README rewritten: pipeline stage table, Mermaid architecture diagram with a module
  map, API endpoint and configuration tables, development commands, repository layout
  and current limitations. The eval table markers are unchanged, so `make eval-publish`
  still refreshes it.

- Local API access control (ADR 0011). Non-loopback `Host` headers get 400, requests
  without the bearer token 401, and writes from a foreign `Origin` 403. The token comes
  from `OROD_API_TOKEN` or `data/api-token` (created once, mode 0600). The dashboard
  calls the API same-origin through the Vite proxy, which adds the token server-side,
  so the browser never holds it. Verified against the live stack: direct call without a
  token 401, rebinding host 400 on the API and 403 on Vite, cross-site write 403, the
  dashboard and its event stream working through the proxy.
- A repository without Python source files now fails in the architect stage with an
  explicit message instead of being reported clean; a mostly non-Python repository is
  analysed with a warning, shown on the Architect card.
- CI (`.github/workflows/ci.yml`): backend lint, mypy, tests and the deterministic
  evaluation gated by `python -m evals run --check-baseline ../docs/evals/latest.json`;
  frontend lint, tests, type check and build. Every step was run in a clean copy of the
  tree, which caught seven graph tests broken by the new language check and a test that
  wrote to the real `data/` directory; both fixed.

- Repairs no longer undo the model's own fix. Because every attempt starts from the base
  revision, the B607 codemod used on a repair brought `shell=True` back on the demo
  repository, and the model never got a second attempt. The codemod now steps in only
  when it covers every selected finding (and never on a reviewer regeneration), and the
  model is told that its previous attempt was discarded, what it changed and what
  validation reported. A passing patch being regenerated is no longer described to the
  model as a validation error. `qwen2.5-coder:14b` on the corpus: auto-fix 11/16 -> 14/16,
  zero regressions, deterministic baseline unchanged; published.
- An untrusted run no longer spends a repair attempt: without consent validation refuses
  every patch. The "previous patch reverted" event is a `run` event, so the dashboard no
  longer counts it as an attempt, and a residual finding reported by two scanners is
  named once in the validation summary.

- Models return search/replace edits instead of unified diffs (ADR 0010). The developer
  node applies them to the full workspace files - not the possibly truncated prompt
  excerpt - and renders the diff itself; a missing or ambiguous excerpt rejects the
  proposal, and the rendered diff passes every existing gate. Measured on the corpus with
  `qwen2.5-coder:14b`, same code otherwise: auto-fix 1/16 -> 11/16, patch validity
  6% -> 100%, rejected diffs 16 -> 0, model calls 50 -> 29, median run 22.7 s -> 7.0 s,
  detection and policy unchanged, zero regressions. The deterministic baseline is
  unchanged. Published to `docs/evals/latest.*` and the README table.
- The new-high-finding comparison now matches in two passes - flagged-line text, then
  source/rule/file - so a flagged line the patch edited without fixing counts as
  unresolved rather than also as a regression. Found through the corpus: the model
  swapped `AutoAddPolicy` for the equally insecure `WarningPolicy`; validation already
  refused the patch, but the report counted one regression.

- Baseline-aware validation (ADR 0009). compileall, Ruff `F` and pytest run on the base
  revision before the first attempt and again after each patch; a check fails only when
  the patch adds a failing file, diagnostic or test, or loses passing tests. Pre-existing
  failures are counted in `tolerated_failures`. pytest always runs, and "no tests
  collected" is reported (`tests_ran: false`) instead of passing silently. `bandit -lll`
  and the repository-wide `shell=True` count left validation; the identity-based
  post-patch rescan covers them.
- Running the checks twice exposed stale bytecode: a size-preserving patch applied within
  a second of the baseline ran unpatched code. compileall now writes hash-checked
  bytecode and pytest runs with `-B`.
- A failed scanner is no longer silent. Each scanner's outcome is stored on the run
  (`scanners`, `scan_complete`), named in its event, and shown in the dashboard's
  Security card, findings tab and run history as an incomplete scan rather than "all
  clear". A run in which every code scanner failed ends `failed`.

- Run lifecycle control (ADR 0008). Concurrent review decisions resume the graph once:
  checks and task launch share one coordinator lock, and each decision is tied to the
  review round it answers. A decision that arrives while the pausing task is still
  writing its checkpoint is held and applied instead of being refused with `409`; this
  race also made `test_review_endpoint_rejects_decisions_for_runs_that_are_not_paused`
  flaky.
- `cancel` no longer rewrites completed or failed runs (HTTP 409), is idempotent for
  cancelled ones, and waits up to `OROD_CANCEL_GRACE_SECONDS` for the run's subprocesses
  and containers to be cleaned up before saving `cancelled`. The dashboard refreshes the
  run when a stop is refused, so it shows the real final state.
- `OROD_MAX_CONCURRENT_RUNS` (default 2) bounds executing runs; later runs wait in
  `queued` with a "Waiting for a free run slot" event.
- At startup, runs a previous process left `queued` or `running` are failed as
  interrupted instead of staying in flight forever; paused runs remain resumable.

- Every patch attempt now starts from the base revision (ADR 0007). The previous attempt's
  recorded diff is reversed with `git apply -R` before a repair or regeneration, and a
  patch is refused on a workspace that still carries changes. Attempts used to stack, so
  validation and the dashboard saw their union while the publisher staged only the latest
  proposal's files - a PR could contain a state that was never validated.
- The publisher refuses to commit unless the working-tree diff equals the validated diff
  byte for byte and the changed-file set equals `changed_files`. The workspace diff comes
  from one canonical command that ignores operator Git config and is rejected, not
  truncated, above `OROD_MAX_FILE_BYTES`.
- "No new high/critical finding" compares findings one-to-one by source, rule, file and
  flagged-line text instead of totals, so trading one high finding for another fails.
  OSV is part of the rescan: unchanged manifests reuse the original matches offline,
  changed manifests are re-queried, and an incomplete lookup fails validation. The
  baseline used to include OSV findings the rescan never produced, which masked
  regressions. The eval regression metric uses the same comparison.
- A regenerated patch is now a complete patch of its own; before, the offline provider saw
  its own previous edit and produced nothing to approve.

- Added one `RepositoryFiles` policy for inventory, manifest discovery, source reads,
  patch targets, Python summaries, residual checks, the built-in scanner and container
  copies. Descriptor-relative `O_NOFOLLOW` opens reject symlink files/parents before
  resolution; regular-file, hidden-path, UTF-8/binary and byte-budget checks are shared.
- Dependency discovery no longer follows internal/external manifest symlinks or reads
  oversized/binary requirements. Fixture copies preserve links for policy rejection.
  Git base reads verify the working path plus the original blob mode, size and text
  content (ADR 0006).
- Strict unified-diff target parsing now requires an exact match with `changed_files`.
  Hidden files, symlink components, binary/oversized files, renames, adds/deletes,
  mode changes and ambiguous metadata are rejected before any patch is applied.
- Test consent defaults to false in the dashboard and is forwarded through the API;
  changing the target, closing or submitting the dialog clears consent. Demo preparation
  no longer implicitly grants trust. Missing consent blocks validation and PR approval.
- GitHub validation now uses an injected Docker runner with no host fallback. It uses
  an offline non-root container, read-only root/input, private tmpfs, resource limits,
  filtered temporary source copies and cleanup on timeout/cancellation (ADR 0005).
  `make validation-image` builds the operator-controlled image. Server-owned fixtures
  still run locally only with explicit consent.
- Built the validation image and passed the live Docker integration test: non-root
  execution, no effective capabilities, blocked outgoing connections, excluded hidden
  files, read-only image paths, all four validation commands and no host cache writes.
- Bandit uses Python isolated mode during scanning; subprocess output is bounded while
  draining, and timeout/cancellation reaps the process group.
- Git repository, monorepo, locked Python/Node environments, `AGENTS.md`, and ADRs.
- FastAPI REST API, persisted SSE event log, reconnect support, cancellation, and health checks.
- LangGraph Architect -> Security -> Developer flow with SQLite checkpoints.
- HTTPS GitHub permission/clone adapter and safe Python AST/dependency inventory.
- Built-in AST, Bandit, Semgrep, OSV, Ollama embedding, and Chroma adapters.
- Structured Ollama patch generation plus deterministic offline demo fallback.
- Path/diff/command safety gates, validation commands, and two-attempt repair routing.
- Validation-gated, write-permission-gated GitHub draft PR publisher; no merge/force-push.
- React/Tailwind dashboard with agents, files/source, findings, events, diff, metrics, and PR state.
- `qwen2.5-coder:14b` and `nomic-embed-text` installed locally.
- Live OSV -> Ollama embedding -> Chroma test: 18/18 advisories cached.
- Live demo run: B602 found, patched, compile/Ruff/Bandit/pytest passed, SSE resume verified.
- Real `qwen2.5-coder:14b` Pydantic structured-output smoke test passed.
- Local frontend CORS accepts both `localhost:5173` and `127.0.0.1:5173`.
- Semgrep resolves through the active backend virtual environment instead of relying on shell `PATH`.
- Structured scanner output uses a larger explicit limit; malformed/truncated JSON is reported instead of becoming a silent zero.
- Test-only Bandit B101 assert findings are filtered, OSV emits its own run event, and clean scans skip patch/validation.
- Live rerun against a real-world Python repository: all scanners completed, no actionable finding, no unnecessary patch attempt.
- Low-severity auto-fix policy separates actionable B607 findings from manual-review B101/B311/B404/B603 noise.
- Patch validation rejects no-op diffs, ignores unrelated pre-existing Ruff style debt, and rescans selected findings.
- AST-guided B607 fallback resolves partial executable paths when the local LLM emits an invalid diff.
- Live run against a real GitHub repository remediated B607, passed compile/Ruff/Bandit checks, and opened a draft PR.
- 20-case hermetic evaluation corpus under `backend/evals/cases/`, covering four expected
  outcomes (fix, manual_review, detect_only, clean) across 19 CWEs plus a negative control.
- `python -m evals run` replays the corpus through the real graph, rescans each workspace
  independently, and reports detection precision/recall/F1, auto-fix rate, patch validity,
  policy compliance, regressions, latency, tokens and cost per model.
- `make eval`, `make eval-list`, `make eval-publish`; reports land in
  `docs/evals/latest.{md,json}` and refresh the README comparison table in place.
- Patch-provider routing is configuration-driven instead of URL-scheme-driven, so fixture
  repositories reach the configured model (ADR 0003).
- `LLMProvider` reports token/latency/failure usage; all providers share one prompt module.
- Anthropic adapter behind the existing port, selected by a `claude-*` chat model, with
  structured outputs and per-model pricing in the cost report.
- Offline mode now falls through to the AST codemod, so the deterministic baseline covers
  B607 as well as B602.
- Deterministic baseline recorded: detection F1 1.00 with zero false positives, auto-fix
  1/16, policy 2/2, 0 regressions.
- LangGraph `interrupt` review node: runs pause in `awaiting_review` until a reviewer
  approves, rejects, or regenerates with written feedback (ADR 0004).
- The publishing invariant is enforced twice - in `after_review` and in `submit_review`.
- Reviewer feedback threaded through the LLM port into the shared prompt as delimited
  operator input; human revisions counted apart from the automatic repair budget.
- `GET /runs` history, `GET /models` discovery, `revision=base` file content via
  `git show HEAD:<path>`, optional per-run model through a caching provider registry.
- `list_runs` orders on a numeric `created_at` column added by a guarded bootstrap
  migration; ordering on the JSON timestamp put zero-microsecond records first.
- SSE resume also accepts an `after` query parameter, because browsers cannot set headers
  on an EventSource.
- Three-pane dashboard: control/history, workspace with a side-by-side diff and a sticky
  review bar, and a terminal-style agent trace. Run state extracted into `useRun`.
- Dashboard text is English; design tokens flattened to borders and surface steps.
- Each pipeline stage now emits under its own agent name. Validation and the review pause
  used to be attributed to `developer`, so neither could be shown as a distinct agent; the
  validator also never emitted a completion.
- Bandit findings are titled from `issue_text` rather than the internal `test_name` slug,
  which is what produced titles like `blacklist`.
- Dashboard rebuilt around the team rather than the log: five agents in pipeline order,
  each carrying its role, state, elapsed time, share of the run, and a sentence derived
  from run data; the handoff between them is named on the connector. The work area below
  shows findings and the diff beside the selected agent's steps and raw events.
- Agent state is derived from the run record plus per-agent lifecycle, never from the last
  event alone - which is what left the developer pulsing "working" on a paused run.
- An agent's card only borrows the run record's answer once that agent has completed in
  the *visible* event stream, so a live run and a replay both report what is known so far.
- `Replay run` re-reveals a finished run's events on a compressed clock; because the whole
  dashboard renders from the event list, replay needs no parallel state machine.
- Scanning moved into a `<dialog>`; history became a chip row; the review decision became
  a docked bar that says why approval is locked instead of only greying out.
- The roster is pinned by `roster.realRun.test.ts` against a recorded real run, so a
  backend or frontend change that breaks the narrative fails a test.
- First real-model suite recorded: `qwen2.5-coder:14b` over the full corpus, published
  alongside the deterministic baseline in `docs/evals/latest.md` and the README table.
- Prepared for public release: README translated to English, MIT license added, and local
  machine paths removed from the recorded dashboard fixture.
- The harness now separates "the model returned nothing" from "the model's diff would not
  apply" and counts the latter, because the two call for different fixes.

## In Progress

- None. The review loop and the agent-centred dashboard are implemented and verified end
  to end, including a browser pass over the live stack.

## Next Exact Task

- Decide what the built-in B607 rewrite should do. It resolves the program with
  `shutil.which`, so a changed `PATH` still decides what runs (`platform-command-search`,
  `sorting-interpreter`). A fixed search path closes that, but breaks programs installed elsewhere, such as Homebrew's.
- Phase 5 (a critic model) of `docs/plans/2026-12-29-rag-ve-dayaniklilik-yol-haritasi.md`: six
  unsafe patches pass validation, one more than before repairs improved. Then Phase 4 (parallel
  scanners) and Phase 6 (README, demo).
- Decide whether repository suppression comments (`# nosec`, `# nosemgrep`) should be
  ignored (`bandit --ignore-nosec`, `semgrep --disable-nosem`): they let repository
  content hide findings. Measure the corpus before and after.
- Record an Anthropic suite next to the published qwen row:
  `make eval-publish MODELS="--model qwen2.5-coder:14b --model claude-opus-5"`; it needs
  `OROD_ANTHROPIC_API_KEY`, which is not configured on this machine.
- Review host-side clone/parsing/scanning boundaries before accepting arbitrary hostile
  third-party repositories. Validation isolation is implemented and tested; exercise an
  operator-built dependency image on a representative trusted GitHub repository next.

## Known Issues

- Validation cannot tell a real fix from one that only silences the scanner; the hard cases
  measure how often that happens. The human review is the only guard.
- The built-in B607 rewrite passes validation without closing the hole (see the next task).
- For `password-hash-md5` the model now picks the guide for `usedforsecurity=False`, which passes
  validation and is unsafe.
- A Poetry project that declares a library without a lockfile and never imports it counts as not
  having it.
- The held-out retrieval queries changed the choice of method, so they no longer test it.
- `qwen2.5-coder:14b` cannot quote some strings that contain escaped quotes: `label-command-formatting`
  fails on the same inexact quote even when shown the right text.
- The Docker isolation test and model suites are not part of CI; CI runs the backend and
  frontend jobs only (both green on GitHub since `55fbcc2`).
- The dashboard relies on the Vite dev proxy for the API token; a production build
  served without it needs its own token handling.
- The validation image's entrypoint allowlist changed with baseline-aware validation;
  run `make validation-image` again, or GitHub validation fails closed.
- Run control assumes a single backend process owns the database. Queued runs live in
  memory; after a restart they are failed as interrupted rather than resumed.
- Dependency remediation covers exact `==` pins in root `requirements*.txt` and
  `pyproject.toml`. Lockfiles (never edited), version ranges, pins with extras, nested
  manifests and transitive dependencies are reported for manual review. The target is the
  highest per-advisory fix, not a full range solve; a target inside another advisory's
  later range is caught by the post-patch lookup and fails validation.
- A pin upgrade is validated with the repository's own checks, which run without the
  package installed, so a breaking API change in the new release is not detected.
- A scanner that failed in the initial scan is left out of the post-patch rescan, so a
  high finding only it would report is not caught; the scan is marked incomplete and the
  validation summary names the scanner.
- The default validation image only includes pytest, Ruff and Bandit; projects needing
  other packages require an operator-maintained image. Hidden config, symlinks, binary
  and oversized files are deliberately excluded from its input copy. Isolation covers
  validation, not the entire host-side analysis pipeline.
- `qwen2.5-coder:14b` still fails 2 of 17 fix cases, both refused by validation rather
  than published: in `hardcoded-password` it imports `os` in the wrong scope, and in
  `hardcoded-tmp-path` its fix breaks an existing test. These are fix-quality failures.
- No Anthropic suite has been recorded; no credential is configured on this machine.
- The corpus has one dependency case, and its OSV recording is a snapshot: re-recording
  can change the result.
- Flask and Paramiko are not installed in the fixture environment. The regression tests of
  `flask-debug-enabled` and `paramiko-auto-add-host-key` run against small stand-ins, so
  they guard the code's own behaviour, not its use of the real library.
- A fallback model served by the same Ollama does not help when Ollama itself is down.
- A run does not show token counts, so usage per model is only visible in an eval report.
- A prompt longer than `OROD_OLLAMA_NUM_CTX` is still cut by Ollama without an error; OROD
  does not measure the prompt before sending it.
- A Starlette deprecation warning recommends future TestClient migration from `httpx` to `httpx2`.
- External Semgrep rules and live OSV access require network availability; deterministic scanners continue.
- Edits must copy indentation exactly; only trailing whitespace and the number of blank lines
  are forgiven. Files with
  CRLF line endings cannot be patched, because the diff parser rejects carriage returns.

## Last Verified Commands

- Repairs as instructions: the version before the change on the 15 new cases, then `python -m
  evals run --model qwen2.5-coder:14b --guides off --guides model --publish` on all 63 cases;
  zero regressions. A run with `OROD_MAX_PATCH_ATTEMPTS=3` on the 48 older cases, before blank
  lines were tolerated, fixed nothing at the third attempt. All 15 real fixes pass the whole
  pipeline when a scripted model returns them. Backend unit 388, integration 249 and e2e 26
  passed, 2 skipped (Docker, one case without a cosmetic fix); Ruff and strict mypy (94 source
  files) passed. The frontend is unchanged.

- Applying the guides: `python -m evals run --model qwen2.5-coder:14b --guides off --guides model`
  on 48 cases with a limit of 3 attempts and again, with `--publish`, at the default 2: the same
  cases fixed and the same unsafe patches in both; 78,440 instead of 101,867 tokens with guides.
  The version before the change fixed the same 4 of the 15 new cases. All 15 real fixes pass the
  whole pipeline when a scripted model returns them. Backend unit 357, integration 204 and e2e 26
  passed, 2 skipped (Docker, one case without a cosmetic fix); Ruff, strict mypy and the
  deterministic baseline check passed. The frontend is unchanged.
- Fix guides: `python -m evals run --model qwen2.5-coder:14b --guides off --guides rule --guides
  model --publish` on 33 cases, run twice with the same outcome, guides and token count in every
  case; without guides every outcome equals the previous published run. The deterministic
  baseline is unchanged. `python -m evals.retrieval.benchmark` on both splits. Backend unit 347,
  integration 159 and e2e 26 passed, with the opt-in Docker test and one case without a
  cosmetic fix skipped; Ruff and strict mypy (93
  source files) passed. Frontend: 85 tests, ESLint and build passed. The dashboard change was
  checked by component tests only, not in a browser.
- Hard cases: `python -m evals run --model qwen2.5-coder:14b --publish` — 33 cases, F1 1.00,
  basic 15/17 as before, hard 0/12; `--tier hard` repeated with the same outcome and output
  token count in every case. `tests/integration/test_hard_cases.py` passed: every attack test
  fails on the original and the cosmetic version and passes on the real fix. All twelve real
  fixes also passed the whole pipeline when a scripted model returned them.
- Model outage recovery: `uv run --no-sync pytest -q` by directory — unit 237, integration
  114 and e2e 26 passed; the opt-in Docker test was skipped because Docker was not running.
  Ruff and strict mypy (81 source files) passed. `npx vitest run` — 81 passed; ESLint and
  build passed. `python -m evals run --model qwen2.5-coder:14b` — 15/17, every case and token
  count equal to the run before the change; the deterministic baseline matches.
  Live, through a proxy in front of the real Ollama: with `qwen2.5-coder:14b` cut off,
  `qwen3-vl:8b-instruct` wrote, repaired and passed the patch; with everything cut off, the
  run waited, and "Try again" after reconnecting produced a validated patch without a scan.
- Model-call groundwork: `python -m evals run --model qwen2.5-coder:14b` on the unmodified
  commit `bc08d3d` reproduced the published suite exactly (15/17, 13,437 tokens). After the
  change: 15/17, the same two failures, no regressions, 13,942 tokens; the deterministic
  baseline matches `docs/evals/latest.json`. The published report was not refreshed.
  `exec-dynamic-code` now needs its repair attempt; it does so with a 4096-token window
  too, so the shorter prompt causes it, not the larger window.
  Backend tests, Ruff, strict mypy, frontend tests, ESLint and build passed.
- Dashboard redesign: `npm test -- --run` 67 passed, `npm run lint`, `npx tsc -b` and
  `npm run build` clean. Browser pass on a copy of the local data at 1440, 1100 and 375px
  in both themes: replay, a published run's diff, a run failing without Ollama, and a live
  demo run from scan to approval using the deterministic codemod (no model).
  Backend code, prompts and routing are unchanged, so `make eval` was not re-run.
- Repair context and live run: `uv run --no-sync pytest -q` — 309 passed, 1 opt-in Docker
  test skipped; Ruff and strict mypy (80 source files) passed. `python -m evals run
  --model qwen2.5-coder:14b --check-baseline ../docs/evals/latest.json` — baseline
  matches, no outcome changed in either suite. After `make validation-image`,
  `OROD_TEST_CONTAINER=1 ... tests/integration/test_container_runtime.py` — 1 passed.
- Scanner input isolation: `uv run --no-sync pytest -q` — 305 passed, 1 opt-in Docker
  test skipped; Ruff and strict mypy (79 source files) passed.
  `python -m evals run --check-baseline ../docs/evals/latest.json` — baseline matches;
  detected rules and outcomes identical for all 21 cases. Live Semgrep (`p/python`)
  through the adapter reported `subprocess-shell-true` in a directory the repository's
  `.semgrepignore` excluded, and left no copy behind.
- Dependency remediation: `uv run --no-sync pytest -q` — 302 passed, 1 opt-in Docker
  test skipped; Ruff and strict mypy (78 source files) passed. `npm test -- --run` — 44
  passed; ESLint and `tsc -b --noEmit` passed.
  `make eval-publish MODELS="--model qwen2.5-coder:14b"` — 21 cases; only
  `vulnerable-dependency` changed (new, met by both suites).
- Rescan coverage: `uv run --no-sync pytest -q` — 288 passed, 1 opt-in Docker test
  skipped; Ruff and strict mypy (76 source files) passed.
  `python -m evals run --check-baseline ../docs/evals/latest.json` — baseline matches.
  Frontend code was unchanged.
- API access control, language check, CI: `uv run --no-sync pytest -q` — 283 passed,
  1 opt-in Docker test skipped; Ruff and strict mypy (76 source files) passed.
  `npm test -- --run` — 44 passed; lint and build passed. All CI steps also passed in a
  clean copy of the tree; `--check-baseline` reports the baseline matches.
- Repair routing and context: `uv run --no-sync pytest -q` — 265 passed, 1 opt-in Docker
  test skipped. A real `qwen2.5-coder:14b` run of `demo://vulnerable-python` failed with
  B607 unresolved before the change and passed validation on attempt 2 after it.
  `make eval-publish MODELS="--model qwen2.5-coder:14b"` — qwen 14/16, reproduced twice.
- Structured edits: `uv run --no-sync pytest -q` — 258 passed, 1 opt-in Docker test
  skipped; Ruff and strict mypy (73 source files) passed. `npm test -- --run` — 42
  passed; `tsc -b --noEmit` passed.
- `python -m evals run --model qwen2.5-coder:14b` before the change (commit `cbdff93`) and
  after it, then `make eval-publish MODELS="--model qwen2.5-coder:14b"`: see Completed.
- Baseline-aware validation and scan completeness: `uv run --no-sync pytest -q` — 235
  passed, 1 opt-in Docker test skipped. After `make validation-image`,
  `OROD_TEST_CONTAINER=1 ... tests/integration/test_container_runtime.py` — 1 passed.
  The stale-bytecode test fails without the fix. Ruff and strict mypy passed.
- Same change: `npm test -- --run` — 42 passed; ESLint and `tsc -b --noEmit` passed.
- `make eval EVAL_ARGS='--out <scratch>'` — unchanged scores (F1 1.00, auto-fix 1/16,
  patch validity 12%, policy 2/2, zero regressions); median run 0.2 s -> 0.5 s. Only two
  summaries changed wording; `shell-injection` now names the test its patch breaks.
- Run lifecycle control: `uv run --no-sync pytest -q` — 212 passed, 1 opt-in Docker test
  skipped, three consecutive runs; the review-flow e2e file passed ten runs in a row.
  New coordinator tests fail against the previous coordinator (9 of 10 before the round
  tests were added). Ruff and strict mypy (71 source files) passed.
- Same change: `npm test -- --run` — 40 passed; ESLint, `tsc -b --noEmit` and
  `npm run build` passed.
- `make eval EVAL_ARGS='--out <scratch>'` — unchanged deterministic baseline: F1 1.00,
  auto-fix 1/16, patch validity 12%, policy 2/2, zero regressions.
- Attempt isolation and identity-based regressions: `uv run --no-sync pytest -q` — 197
  passed, 1 opt-in Docker test skipped. New tests fail against the previous graph builder.
- Same change: `ruff check src tests evals containers ../scripts/verify_ollama.py` and
  strict mypy (71 source files) passed. Frontend code was unchanged.
- `make eval EVAL_ARGS='--out <scratch>'` — 20/20 cases, unchanged deterministic
  baseline: F1 1.00, auto-fix 1/16, patch validity 12%, policy 2/2, zero regressions.
- Shared file policy: `uv run --no-sync pytest -q` — 178 passed, 1 opt-in Docker
  test skipped in the default run. The live Docker test was run separately and passed.
- Shared file policy: `make lint` — Ruff, strict mypy (70 source files) and frontend
  ESLint passed. `git diff --check` passed. Frontend code was unchanged.
- `make eval EVAL_ARGS='--out /private/tmp/orod-file-policy-eval'` — 20/20 cases,
  unchanged F1 1.00, auto-fix 1/16, patch validity 12%, policy 2/2 and zero regressions.
- Security/trust update: `uv run pytest -q` — 123 passed, 1 opt-in Docker test skipped
  in the default run. After starting Docker and building the image,
  `OROD_TEST_CONTAINER=1 uv run --no-sync pytest -q tests/integration/test_container_runtime.py`
  — 1 passed, including all four real container validation commands.
- Security/trust update: `npm test -- --run` — 39 passed; frontend lint and build passed.
- Security/trust update: `make lint` — Ruff, strict mypy (69 source files), frontend ESLint.
- `make eval EVAL_ARGS='--out /private/tmp/orod-security-review-eval'` — 20/20 cases,
  unchanged deterministic baseline: F1 1.00, auto-fix 1/16, patch validity 12%, policy 2/2,
  zero regressions. Published model comparison preserved.
- `backend/.venv/bin/pytest -q` — 79 passed.
- `backend/.venv/bin/mypy src evals` — passed, strict mode, 67 files.
- `backend/.venv/bin/ruff check src tests evals ../scripts/verify_ollama.py` — passed.
- `npm test -- --run` — 31 passed; `npm run lint`, `tsc -b --noEmit`, `npm run build` clean.
- `python -m evals run` — 20/20 case runs; deterministic baseline unchanged (F1 1.00,
  auto-fix 1/16, 0 regressions), so the agent-attribution change is behaviour-neutral.
- Browser pass over the live stack (Playwright, 1600x1000): a real
  `demo://vulnerable-python` run with `qwen2.5-coder:14b`, every agent panel, the findings
  tab and a full replay - no console errors.
- Live Ollama run through the dashboard: all health components `ok`, run paused for review,
  approval correctly disabled because validation failed.
- Live review loop against `demo://vulnerable-python`: pause, regenerate with feedback,
  reject, and approve all verified over HTTP.
- `cd frontend && npm run lint` — passed.
- `cd frontend && npm test -- --run` — 10 passed.
- `cd frontend && npm run build` — passed.
- `git diff --check` — passed.
- Live `GET /api/v1/health` — all components `ok`.
- Live demo REST/SSE run and safe file-content endpoint — passed.
- Ollama structured-output smoke script — passed.

## Decisions

- Python-only MVP.
- Ollama / `qwen2.5-coder:14b`; embeddings / `nomic-embed-text`.
- OSV package/version matching is authoritative; Chroma is context only.
- Automatic draft PR only for writable repositories; never auto-merge.
- Publishing remains disabled by default until explicitly enabled for a trusted target.
- Explicit test consent for every repository; container-only GitHub validation. The
  wider host-side analysis pipeline is not yet a sandbox for arbitrary hostile repos.
- Provider choice follows the configured chat model; `claude-*` selects the Anthropic
  adapter, anything else selects Ollama.
- Evaluation fixtures are never tuned to improve a result; a gap is fixed in the pipeline
  or recorded as a known issue.
