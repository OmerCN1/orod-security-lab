# OROD — Autonomous Refactoring and Code Security Team

[![CI](https://github.com/OmerCN1/orod-security-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/OmerCN1/orod-security-lab/actions/workflows/ci.yml)
![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?logo=python&logoColor=white)
![Local first](https://img.shields.io/badge/LLM-Ollama%20(local)-000000)
![Draft PRs only](https://img.shields.io/badge/publishing-draft%20PRs%20only-2ea44f)
![License: MIT](https://img.shields.io/badge/license-MIT-blue)

![A scan of a sample repository, from the first finding to an approved draft pull request](docs/media/orod-demo.webp)

*The real dashboard with sample data; the repository, findings and timings are made up.*

OROD is a team of agents that finds security problems in a Python repository, writes the
fix, proves the fix against the original code and, only after you approve it, opens a
**draft** pull request. It is built on LangGraph and runs a local model through Ollama.

The model is one part of a mostly deterministic pipeline. Scanners decide what is
vulnerable, OROD builds the diff, validation decides whether a patch is acceptable, and a
person decides whether it is published. The model only writes code edits.

With a local model (`qwen2.5-coder:14b`), OROD fixes **15 of the 17 basic cases** in its own
test corpus, with no regressions, and **12 of the 42 hard cases**, which need knowledge of a
library. Without its fix guides the numbers are 15 and 6. See [Evaluation](#evaluation).

## Contents

- [What makes it different](#what-makes-it-different)
- [How a run works](#how-a-run-works)
- [The dashboard](#the-dashboard)
- [Under the hood](#under-the-hood): [detection](#detection), [retrieval](#where-rag-fits), [patches](#patches), [model outages](#when-the-model-does-not-answer), [validation](#validation), [review and publishing](#review-and-publishing)
- [Architecture](#architecture) and [technology](#technology)
- [Evaluation](#evaluation)
- [Quick start](#quick-start)
- [API](#api) and [configuration](#configuration)
- [Security boundary](#security-boundary)
- [Development](#development)
- [Current limitations](#current-limitations)

## What makes it different

- **Detection is deterministic.** Bandit, Semgrep and a built-in AST scanner find code
  issues. Dependencies are matched against OSV by exact package and version. The model
  never decides whether something is vulnerable.
- **The model never writes a diff.** It returns search/replace edits. OROD applies them to
  the real files and renders the diff itself. On the corpus this change alone raised the
  auto-fix rate from 1/16 to 11/16 ([ADR 0010](docs/decisions/0010-structured-edits-instead-of-model-diffs.md)).
- **A patch is compared with the original code.** The same checks run before and after it.
  A repository that already has failing tests can still be fixed, but a patch may not
  break anything that worked.
- **A failed scan is never reported as clean.** Each scanner's outcome is recorded, and a
  run with a missing scanner is shown as incomplete.
- **A missing model does not end the run.** The call is repeated, then a fallback model
  takes over. If nothing answers, the findings are kept and one click tries again.
- **A person decides.** The graph pauses before publishing. Approval is refused for a patch
  that did not pass validation, once in the API and again in the graph.
- **It is measured.** 63 controlled cases go through the real pipeline, and CI fails if the
  deterministic result gets worse.

## How a run works

```mermaid
flowchart LR
  A["Architect"] -->|files| S["Security"]
  S -->|selected findings| D["Developer"]
  S -->|nothing to fix| E["Run ends"]
  D -->|patch| V["Validator"]
  V -->|"failed, one repair left"| D
  V -->|verdict| R{"Reviewer: you"}
  R -->|send back with a note| D
  R -->|"approve, if validation passed"| P["Draft PR"]
  R -->|reject| E
```

| Stage | Agent | What it does |
|---|---|---|
| 1 | **Architect** | Clones or prepares the repository, lists its files and dependencies, and stops a repository that contains no Python. |
| 2 | **Security** | Runs the code scanners and OSV, removes duplicate findings, and separates what can be fixed automatically from what needs a person. |
| 3 | **Developer** | Asks the model for edits to the code findings and moves vulnerable pins to a fixed release. |
| 4 | **Validator** | Compares the patch with the original revision and scans again. A failed patch goes back to the Developer once. |
| 5 | **Reviewer** | You. Approve, reject, or send the patch back with a note. |
| 6 | **Publish** | Commits only if the working tree still matches the validated diff exactly, then opens a draft PR through GitHub CLI. |

Every attempt starts again from the original revision, whether it is an automatic repair or
one you asked for. The stored diff is always exactly one attempt, and the pull request
contains exactly what was validated.

## The dashboard

![The review step in the dark theme, with sample data](docs/media/orod-review-dark.webp)

The interface is drawn like a railway signal panel. A patch travels along a line of five
stations and cannot reach the pull request until the signals are clear.

- **Run line.** Each agent is a station that shows its state, a sentence about what it did
  and how long it took. The bar before the last stop is red while validation blocks the
  patch and amber while it waits for you. A patch that was sent back is drawn as an arc.
- **Findings.** Grouped into those handed to the Developer and those left for you, with the
  flagged source lines, severity, CWE, fixed versions, advice and references.
- **Patch.** A side-by-side diff for each changed file, with the explanation.
- **Agent details.** Every scanner, attempt and check, plus the raw event log.
- **Decision bar.** Approve, send back or reject. Approve is locked, with the reason, when
  validation failed. When no model answered, it offers to try again instead.
- **Replay.** Any finished run can be played again from its recorded events.

Colour is used only for state, and every state also has an icon. There are light and dark
themes and a phone layout. Fonts are bundled, so the page loads nothing from other sites.

## Under the hood

### Detection

| Source | What it finds | Notes |
|---|---|---|
| Built-in scanner | `shell=True` and `eval` calls | Reads the Python syntax tree, needs nothing installed |
| [Bandit](https://bandit.readthedocs.io) | Common Python security problems | Runs on a filtered copy of the repository |
| [Semgrep](https://semgrep.dev) | The `p/python` rule set | Rules are downloaded, metrics are off, skipped for demo repositories |
| [OSV](https://osv.dev) | Known vulnerable dependencies | Exact package and version lookup |

Findings that several scanners report are merged. The routing policy then selects what may
be fixed automatically. For example, Bandit's `assert` (B101) and weak random (B311)
findings are reported but left for a person, because a safe rewrite depends on intent.

### Where RAG fits

Retrieval has two separate jobs.

**Fix guides, for the model.** OROD ships 58 short guides, each about one situation: a sort
column that cannot be a bound parameter, a password hash, a shell pipeline. For each finding it
will patch, OROD takes the guides written for the scanner's rule, leaves
out those for a library the repository neither declares nor imports, and lets the run's model pick
the one that fits the flagged function, or none. That guide goes into the patch prompt and is
shown with the finding in the dashboard. When picking fails, the plain rule lookup is used and
the run says so.

Embeddings were tried for this job and left out, because they were no better than looking up
the rule. The comparison is in [Evaluation](#is-the-right-guide-found), the reasoning in
[ADR 0014](docs/decisions/0014-fix-guides-picked-by-the-model.md).

**Package advisories, for the reader.** Advisories that OSV returns for the repository's
dependencies are embedded with `nomic-embed-text` in a local Chroma index. The two closest are
shown with each code finding. The model does not see them: they describe packages, not the
flagged code. This runs only when the scan indexed at least one advisory.

Similar text is not evidence, so neither job adds, removes or ranks a finding.

### Patches

For a code finding, the model returns edits such as this one:

```json
{
  "path": "app.py",
  "search": "    return eval(text)",
  "replace": "    return ast.literal_eval(text)"
}
```

The `search` text must occur exactly once in the file, otherwise the proposal is rejected.
Only trailing spaces and the number of blank lines may differ.
OROD applies the edits, renders the unified diff and checks its paths, size and file types.
The diff may only touch existing text files.

Dependencies do not use the model. OROD moves an exact pin to the smallest release that
clears all of its selected advisories, taken from OSV's own fixed versions, and adds that
change to the same patch
([ADR 0012](docs/decisions/0012-deterministic-dependency-remediation.md)).

If a repair is needed, the model gets each problem as an instruction: the edit that adds a
missing import, the error a test printed, or the nearest text in the file when its quote was
wrong. A model that sends the refused patch again is asked once for a different one, and then
the attempt ends ([ADR 0015](docs/decisions/0015-repairs-as-instructions.md)). Your note for a sent-back patch goes to the same place, marked as
reviewer feedback.

### When the model does not answer

| What happens | What OROD does |
|---|---|
| The connection drops or the server reports an error | Asks again, up to three times, with a growing pause |
| The call takes too long, the model is missing or the key is wrong | Does not repeat it; moves on at once |
| The first model is out | Asks `OROD_FALLBACK_MODEL`, if you set one |
| No model answers | Keeps the findings and waits. **Try again** asks the model without a new scan |

Each step is shown on the run line, and the patch names the model that wrote it. A fallback
in the same Ollama cannot help when Ollama itself is down
([ADR 0013](docs/decisions/0013-model-outage-recovery.md)).

### Validation

A patch passes only if all of these hold:

| Check | Fails when the patch |
|---|---|
| `compileall` | adds a file that does not compile |
| Ruff (`F` rules) | adds an error such as an undefined name or unused import |
| pytest | adds a failing test, or fewer tests pass than before |
| Second scan | leaves a selected finding in place, or adds a high or critical one |

Failures that were already there are counted and reported, not blamed on the patch. If
pytest finds no tests, the result says so instead of looking like a pass. For GitHub
repositories these checks run in an offline container
([ADR 0009](docs/decisions/0009-baseline-aware-validation-and-scan-completeness.md)).

### Review and publishing

The run pauses at a LangGraph interrupt. Its checkpoint is in SQLite, so a paused run
survives a restart of the backend.

After approval, OROD creates the branch `orod/security-<run id>`, commits the validated
diff, pushes it and opens a draft pull request. It has no code path that merges or
force-pushes. Publishing is off by default, and demo repositories never open a pull request.

## Architecture

The code follows a ports-and-adapters layout. Dependencies point
`API -> Application -> Domain/Ports <- Adapters`, and each agent is an `AgentPlugin` that
returns a LangGraph subgraph. The domain does not import FastAPI, Chroma, Ollama or the
GitHub CLI, so each of them can be replaced or faked in a test.

```mermaid
flowchart TD

subgraph group_dashboard["Dashboard"]
  node_dashboard_app["Dashboard<br/>[App.tsx]"]
  node_api_client["API client<br/>[client.ts]"]
  node_run_hook["Run lifecycle<br/>[useRun.ts]"]
  node_replay["Event replay<br/>[useReplay.ts]"]
end

subgraph group_api["API and runs"]
  node_runs_api["Run routes<br/>[runs.py]"]
  node_coordinator["Run coordinator<br/>[run_analysis.py]"]
  node_event_stream["Event streaming<br/>[stream_events.py]"]
  node_vulnerability_sync["Advisory sync"]
end

subgraph group_workflow["Agent workflow"]
  node_team_graph["Security team graph<br/>[builder.py]"]
  node_repository_stage["Repository survey<br/>[__init__.py]"]
  node_security_stage["Security analysis<br/>[__init__.py]"]
  node_finding_selection["Finding selection<br/>[routing.py]"]
  node_developer_stage["Patch development<br/>[__init__.py]"]
  node_validation_stage["Patch validation"]
  node_review_stage["Human review<br/>[routing.py]"]
  node_publish_stage["Draft PR publishing<br/>[cli.py]"]
end

subgraph group_integrations["Repository and security"]
  node_repository_adapter["Git repository<br/>[git.py]"]
  node_scanner_adapters["Security scanners"]
  node_llm_routing["Patch providers<br/>[routing.py]"]
  node_osv_adapter["OSV advisories<br/>[osv.py]"]
end

subgraph group_state["Run and advisory state"]
  node_run_store[("Run event store<br/>[sqlite.py]")]
  node_storage_ports["Storage contracts<br/>[storage.py]"]
  node_advisory_store[("Advisory index<br/>[chroma.py]")]
end

node_user(("User"))
node_github_service["GitHub"]
node_model_service["LLM service"]
node_docker_service["Docker validation"]

node_user -->|"starts and reviews"| node_dashboard_app
node_dashboard_app -->|"controls run"| node_run_hook
node_run_hook -->|"requests run"| node_api_client
node_api_client -->|"calls API"| node_runs_api
node_runs_api -->|"coordinates"| node_coordinator
node_coordinator -->|"runs workflow"| node_team_graph
node_team_graph -->|"surveys repository"| node_repository_stage
node_team_graph -->|"runs security analysis"| node_security_stage
node_security_stage -->|"returns findings"| node_finding_selection
node_finding_selection -->|"routes selected findings"| node_developer_stage
node_team_graph -->|"proposes fixes"| node_developer_stage
node_developer_stage -->|"validates patch"| node_validation_stage
node_validation_stage -->|"routes outcome"| node_review_stage
node_review_stage -->|"requests regeneration"| node_developer_stage
node_review_stage -->|"approves validated patch"| node_publish_stage
node_repository_stage -->|"prepares repository"| node_repository_adapter
node_security_stage -->|"runs scanners"| node_scanner_adapters
node_developer_stage -->|"requests patch"| node_llm_routing
node_llm_routing -.->|"requests generation"| node_model_service
node_validation_stage -->|"validates changes"| node_repository_adapter
node_repository_adapter -->|"clones repository"| node_github_service
node_validation_stage -.->|"runs trusted tests"| node_docker_service
node_publish_stage -.->|"opens draft PR"| node_github_service
node_coordinator -->|"persists run"| node_run_store
node_team_graph -->|"records events"| node_run_store
node_run_hook -->|"subscribes to events"| node_event_stream
node_event_stream -->|"reads event history"| node_run_store
node_run_hook -->|"replays events"| node_replay
node_vulnerability_sync -->|"fetches advisories"| node_osv_adapter
node_osv_adapter -->|"indexes advisories"| node_advisory_store
node_team_graph -->|"searches advisories"| node_advisory_store

click node_dashboard_app "https://github.com/omercn1/orod-security-lab/blob/main/frontend/src/App.tsx"
click node_api_client "https://github.com/omercn1/orod-security-lab/blob/main/frontend/src/api/client.ts"
click node_run_hook "https://github.com/omercn1/orod-security-lab/blob/main/frontend/src/features/runs/useRun.ts"
click node_replay "https://github.com/omercn1/orod-security-lab/blob/main/frontend/src/features/runs/useReplay.ts"
click node_runs_api "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/api/routes/runs.py"
click node_coordinator "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/application/run_analysis.py"
click node_event_stream "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/application/stream_events.py"
click node_team_graph "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/graph/builder.py"
click node_repository_stage "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/agents/architect/__init__.py"
click node_security_stage "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/agents/security/__init__.py"
click node_finding_selection "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/graph/routing.py"
click node_developer_stage "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/agents/developer/__init__.py"
click node_validation_stage "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/adapters/repository/validation_checks.py"
click node_review_stage "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/graph/routing.py"
click node_publish_stage "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/adapters/github/cli.py"
click node_repository_adapter "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/adapters/repository/git.py"
click node_scanner_adapters "https://github.com/omercn1/orod-security-lab/tree/main/backend/src/orod/adapters/scanners"
click node_llm_routing "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/adapters/llm/routing.py"
click node_osv_adapter "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/adapters/scanners/osv.py"
click node_run_store "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/adapters/persistence/sqlite.py"
click node_storage_ports "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/ports/storage.py"
click node_advisory_store "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/adapters/vector/chroma.py"
click node_vulnerability_sync "https://github.com/omercn1/orod-security-lab/blob/main/backend/src/orod/application/sync_vulnerabilities.py"

classDef toneNeutral fill:#f8fafc,stroke:#334155,stroke-width:1.5px,color:#0f172a
classDef toneBlue fill:#dbeafe,stroke:#2563eb,stroke-width:1.5px,color:#172554
classDef toneAmber fill:#fef3c7,stroke:#d97706,stroke-width:1.5px,color:#78350f
classDef toneMint fill:#dcfce7,stroke:#16a34a,stroke-width:1.5px,color:#14532d
classDef toneRose fill:#ffe4e6,stroke:#e11d48,stroke-width:1.5px,color:#881337
classDef toneIndigo fill:#e0e7ff,stroke:#4f46e5,stroke-width:1.5px,color:#312e81
classDef toneTeal fill:#ccfbf1,stroke:#0f766e,stroke-width:1.5px,color:#134e4a
class node_dashboard_app,node_api_client,node_run_hook,node_replay,node_user toneBlue
class node_runs_api,node_coordinator,node_event_stream,node_vulnerability_sync toneAmber
class node_team_graph,node_repository_stage,node_security_stage,node_finding_selection,node_developer_stage,node_validation_stage,node_review_stage,node_publish_stage toneMint
class node_repository_adapter,node_scanner_adapters,node_llm_routing,node_osv_adapter toneRose
class node_run_store,node_storage_ports,node_advisory_store,node_github_service,node_model_service,node_docker_service toneIndigo
```

| Layer | Key modules |
|---|---|
| Dashboard | [`App.tsx`](frontend/src/App.tsx), [`useRun.ts`](frontend/src/features/runs/useRun.ts), [`useReplay.ts`](frontend/src/features/runs/useReplay.ts), [`RunLine.tsx`](frontend/src/features/agents/RunLine.tsx), [`client.ts`](frontend/src/api/client.ts) |
| API and runs | [`runs.py`](backend/src/orod/api/routes/runs.py), [`run_analysis.py`](backend/src/orod/application/run_analysis.py), [`stream_events.py`](backend/src/orod/application/stream_events.py), [`sync_vulnerabilities.py`](backend/src/orod/application/sync_vulnerabilities.py) |
| Agent workflow | [`builder.py`](backend/src/orod/graph/builder.py), [`routing.py`](backend/src/orod/graph/routing.py), [`agents/`](backend/src/orod/agents) |
| Adapters | [`scanners/`](backend/src/orod/adapters/scanners), [`llm/`](backend/src/orod/adapters/llm), [`repository/`](backend/src/orod/adapters/repository), [`github/cli.py`](backend/src/orod/adapters/github/cli.py) |
| State | [`sqlite.py`](backend/src/orod/adapters/persistence/sqlite.py), [`chroma.py`](backend/src/orod/adapters/vector/chroma.py), [`ports/storage.py`](backend/src/orod/ports/storage.py) |

Each run uses its UUID as the LangGraph `thread_id`. Checkpoints go to SQLite. Application
events are stored separately with a sequence number per run, so the dashboard can reconnect
to the event stream or replay a finished run. More detail is in
[`docs/architecture.md`](docs/architecture.md).

### Technology

| Area | Used for it |
|---|---|
| Agent workflow | LangGraph with SQLite checkpoints |
| Models | Ollama (local) or Anthropic, behind one interface and one shared prompt |
| Retrieval | Fix guides by scanner rule, picked by the model; Chroma and `nomic-embed-text` for advisories |
| Security data | Bandit, Semgrep, OSV |
| Backend | Python 3.12, FastAPI, Pydantic, server-sent events |
| Frontend | React 19, TypeScript, Tailwind CSS, Vite |
| Isolation | Docker |
| Quality | pytest, mypy, Ruff, Vitest, ESLint, GitHub Actions |

## Evaluation

OROD is measured against a controlled corpus of 63 small repositories. Each has a known
vulnerability (or none), an expected finding and an expected outcome, and goes through the
real agent pipeline.

<!-- EVAL_TABLE_START -->

| Model | Detection F1 | Recall | Precision | Auto-fix rate | Hard cases | Validated but unsafe | Patch validity | Policy | Regressions | Median run | Tokens | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `deterministic-baseline` | 1.00 | 100% | 100% | 3% (2/59) | 0/42 | 2 | 15% | 2/2 | 0 | 0.6s | 0 | $0.00 |
| `qwen2.5-coder:14b (guides: off)` | 1.00 | 100% | 100% | 36% (21/59) | 6/42 | 7 | 77% | 2/2 | 0 | 17.2s | 83,813 | $0.00 |
| `qwen2.5-coder:14b (guides: model)` | 1.00 | 100% | 100% | 46% (27/59) | 12/42 | 6 | 83% | 2/2 | 0 | 21.9s | 117,103 | $0.00 |

<!-- EVAL_TABLE_END -->

- **Auto-fix rate** counts the 59 cases that expect a validated patch: 17 basic, 42 hard.
- **Hard cases** need more than the flagged line: a sort column that cannot be a bound
  parameter, a password hash, a TLS context. A hidden attack test decides them.
- **Validated but unsafe** counts patches that passed OROD's own checks although the attack
  still works.
- **Patch validity** is the share of proposed patches that could be applied.
- **Policy** counts cases where the pipeline should decline and leave the decision to a person.
- **Regressions** counts patches that introduced a new high or critical finding.
- The **`deterministic-baseline`** row shows what OROD fixes with no model. Subtract it from
  a model row to see what the model adds.

The two model rows differ only in the [fix guides](#where-rag-fits) in the prompt: none, or
the one the model picks, which is the default.

**The guides help.** With them the model fixes 27 of the 59 cases instead of 21: twelve hard
cases instead of six, for about 40% more tokens. The hard cases were written in three sets, the
last two by an author who saw neither the guides nor OROD. With guides the model fixes 4 of 12,
3 of 15 and 5 of 15; without them 1, 1 and 4. It is still a small corpus.

**Repairs help a little.** A refused patch now comes back to the model as instructions. On the
newest 15 cases, whose results were not seen until the code was final, that raised 4 fixes to 5.
What fails after that is mostly the fix itself. A third attempt was tried on 44 cases and fixed
none, so the limit stays at two.

**A few unsafe patches still pass**, six with guides and seven without. Examples are a template
that marks one field as `safe`, and MD5 for passwords marked `usedforsecurity=False`. A passed
validation means that nothing broke and the scanner is quiet. It does not prove that the hole is
closed, which is why a person decides.

#### Is the right guide found?

71 small files, each with one Bandit finding. For 57 of them the library has a guide that
solves it; for 14 it has none, and the right answer is no guide.

| Method | Right guide first | Guide given when none fits | Time per finding |
|---|---|---|---|
| Rule lookup | 44/57 | 3/14 | under 1 ms |
| Embedding | 40/57 | 3/14 | 23 ms |
| Embedding and keywords | 41/57 | 3/14 | 24 ms |
| Rule lookup, then embedding | 42/57 | 3/14 | 23 ms |
| **Rule lookup, then the model picks one** | **54/57** | **1/14** | 1.6 s |
| Embedding, then the model picks one | 53/57 | 4/14 | 2.7 s |

These numbers describe small, single-problem repositories. They show that the pipeline works
and let models be compared; they do not predict the fix rate on a large codebase.

```bash
make eval                                     # baseline without a model
make eval MODELS="--model qwen2.5-coder:14b"  # compare a model with the baseline
make eval-publish MODELS="--model qwen2.5-coder:14b"  # also refresh this table
make eval-retrieval                           # is the right guide found?
make eval-list                                # list the corpus
```

Metric definitions and how to add a case are in [`docs/evals.md`](docs/evals.md). The result
of every case is in [`docs/evals/latest.md`](docs/evals/latest.md).

## Quick start

**Requirements:** macOS or Linux, Python 3.12, [`uv`](https://docs.astral.sh/uv/),
Node.js 22+, [Ollama](https://ollama.com), Git and
[GitHub CLI](https://cli.github.com). Validating a GitHub repository also needs Docker.

```bash
git clone https://github.com/OmerCN1/orod-security-lab.git
cd orod-security-lab
cp .env.example .env
make install
ollama pull qwen2.5-coder:14b
ollama pull nomic-embed-text
```

Start the backend and the frontend in two terminals:

```bash
make backend    # API on http://localhost:8000
```

```bash
make frontend   # dashboard on http://localhost:5173
```

Open the dashboard, tick **I trust this repository and allow its tests to run**, and press
**Start scan**. The form already holds `demo://vulnerable-python`, a small repository that
ships with OROD. It needs no GitHub account and goes all the way to the review step.

To try OROD without a model, set `OROD_USE_LLM=false` in `.env`. Only the built-in rewrites
are used then, which is enough for the demo.

### Scanning a GitHub repository

1. Sign in with `gh auth login`. OROD accepts only repositories you can push to.
2. Set `OROD_ENABLE_GITHUB_PUBLISH=true` in `.env` if you want it to open draft PRs.
3. Build the validation image once, and again after upgrading OROD:

   ```bash
   make validation-image
   ```

4. Enter the repository's HTTPS URL and tick the trust box.

Without the trust box, OROD still scans and proposes a patch, but validation and publishing
are blocked. Consent is cleared when you change the repository or close the dialog.

### Using a Claude model

Set `OROD_ANTHROPIC_API_KEY` and choose a `claude-*` model in the scan form, or make it the
default with `OROD_CHAT_MODEL`. The findings and the affected source files are then sent to
Anthropic. No Claude result has been published in the evaluation yet.

### Troubleshooting

| What you see | What to do |
|---|---|
| "Ollama not available" in the header | Start Ollama and check `OROD_OLLAMA_BASE_URL` |
| The model is "not available" in the scan form | Run `ollama pull` with the model's name |
| "API not reachable" | Start the API with `make backend`, then reload |
| Container validation unavailable | Start Docker and run `make validation-image` |
| Scan incomplete | The Security station names the scanner that failed. Semgrep and OSV need internet access. |

To check that Ollama returns structured output correctly:

```bash
cd backend && .venv/bin/python ../scripts/verify_ollama.py
```

## API

The API answers only loopback hosts and requires a bearer token. On first start the backend
writes the token to `data/api-token` with mode 0600. The dashboard's dev server adds it for
you, so the browser never sees it. With `curl`, pass it yourself:

```bash
curl -H "Authorization: Bearer $(cat data/api-token)" http://127.0.0.1:8000/api/v1/runs
```

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/api/v1/runs` | Start a run |
| `GET` | `/api/v1/runs`, `/api/v1/runs/{id}` | List runs or fetch one |
| `GET` | `/api/v1/runs/{id}/events` | Event stream, resumable with `Last-Event-ID` |
| `GET` | `/api/v1/runs/{id}/findings`, `/patch`, `/pull-request` | Results of a run |
| `GET` | `/api/v1/runs/{id}/files`, `/files/content` | Files in the workspace |
| `POST` | `/api/v1/runs/{id}/review` | Approve, reject or regenerate a paused run |
| `POST` | `/api/v1/runs/{id}/cancel` | Stop a run |
| `POST` | `/api/v1/vulnerability-index/sync` | Refresh the OSV advisory index |
| `GET` | `/api/v1/models` | Models that can be chosen |
| `GET` | `/api/v1/health` | State of the database, Chroma, Ollama, Git and GitHub |

The full description is in [`docs/api.md`](docs/api.md).

## Configuration

All settings are environment variables with the `OROD_` prefix, read from `.env`. These are
the most important ones; [`.env.example`](.env.example) has more.

| Variable | Default | Meaning |
|---|---|---|
| `OROD_CHAT_MODEL` | `qwen2.5-coder:14b` | Model that writes the edits |
| `OROD_EMBEDDING_MODEL` | `nomic-embed-text` | Model that embeds advisories |
| `OROD_OLLAMA_BASE_URL` | `http://localhost:11434` | Where Ollama runs |
| `OROD_OLLAMA_NUM_CTX` | `16384` | Context window requested from Ollama, in tokens |
| `OROD_OLLAMA_MAX_OUTPUT_TOKENS` | `2048` | Longest answer accepted from an Ollama model |
| `OROD_GUIDE_RETRIEVAL` | `model` | How a fix guide is found: `off`, `rule` or `model` |
| `OROD_MAX_PATCH_ATTEMPTS` | `2` | Patches written for one run, the first and its repairs |
| `OROD_LLM_TIMEOUT_SECONDS` | `180` | Time limit for one model call |
| `OROD_FALLBACK_MODEL` | *(empty)* | Model asked when the first one does not answer |
| `OROD_ANTHROPIC_API_KEY` | *(empty)* | Needed for `claude-*` models |
| `OROD_USE_LLM` | `true` | `false` uses only the built-in rewrites |
| `OROD_ENABLE_EXTERNAL_SCANNERS` | `true` | `false` turns Semgrep off |
| `OROD_REQUIRE_HUMAN_APPROVAL` | `true` | Pause for a decision before publishing |
| `OROD_ENABLE_GITHUB_PUBLISH` | `false` | Allow opening draft PRs |
| `OROD_VALIDATION_IMAGE` | `orod-validation:local` | Image used to validate GitHub repositories |
| `OROD_MAX_CONCURRENT_RUNS` | `2` | Further runs wait in a queue |
| `OROD_MAX_DIFF_LINES` | `800` | Larger patches are rejected |
| `OROD_MAX_FILE_BYTES` | `1000000` | Larger files are not read |
| `OROD_API_TOKEN` | *(empty)* | Leave empty to use `data/api-token` |

> [!WARNING]
> With `OROD_REQUIRE_HUMAN_APPROVAL=false`, a patch that passes validation is approved
> automatically. If publishing is also on, a draft pull request opens without asking you.

## Security boundary

**What leaves your machine.** Package names and versions go to OSV. Semgrep downloads its
rules. GitHub is contacted to clone and publish. Source code is sent to a model provider
only if you choose a Claude model, for a run or as the fallback.

**What protects your machine and repository:**

- **Repository content is untrusted data.** It is marked as such in the prompt and never
  treated as instructions. Model output is never passed to a shell; commands use fixed
  programs and argument lists.
- **Tests run only with your consent.** For GitHub repositories they run in a container
  with no network, a read-only root, an unprivileged user, no capabilities, and memory,
  CPU and process limits. If Docker is missing, validation is blocked; it never falls back
  to your machine.
- **Files are checked before use.** Symbolic links, binary files, hidden secret files and
  oversized diffs are rejected, and every path is verified to be inside the workspace.
- **The local API is protected.** Other websites cannot reach it through your browser: it
  checks the host and origin of a request and requires the token.
- **Dependencies are never installed from a repository.** A project that needs more than
  the default image provides needs an image that you build.

**What is not isolated.** Cloning, scanning and publishing run on your machine. The container
covers validation only, and it shares the host's kernel. OROD is meant for repositories you
trust, not for arbitrary hostile code. The full analysis is in
[`docs/threat-model.md`](docs/threat-model.md).

## Development

| Command | What it does |
|---|---|
| `make install` | Install backend and frontend dependencies |
| `make backend` / `make frontend` | Run the API / the dashboard with reload |
| `make test` | Run both test suites |
| `make lint` | Ruff, mypy and ESLint |
| `make format` | Format the backend |
| `make eval` | Run the evaluation corpus |
| `make validation-image` | Build the validation image |

[CI](.github/workflows/ci.yml) runs the linters, type checks, both test suites and the
frontend build. It also runs the evaluation without a model and fails if a case that used to
pass no longer does. The Docker isolation test and model runs are not part of CI.

```text
backend/
  src/orod/
    api/            FastAPI routes and access control
    application/    run coordinator, event streaming, advisory sync
    domain/         models and policies, with no infrastructure imports
    ports/          protocols that the adapters implement
    agents/         architect, security and developer plugins
    graph/          LangGraph team builder and routing
    adapters/       scanners, model providers, Git, GitHub, SQLite, Chroma
  evals/            corpus, runner, metrics and report
  containers/       validation image
  tests/            unit, integration and end-to-end tests
frontend/src/
  features/agents/  run line, agent details and the text that describes a run
  features/runs/    home page, scan form, run list, event stream and replay
  features/patch/   diff and decision bar
  features/findings/
docs/               architecture, API, evaluation, threat model, decisions
```

| Document | Contents |
|---|---|
| [`docs/STATUS.md`](docs/STATUS.md) | Finished work, known issues and the next task |
| [`docs/architecture.md`](docs/architecture.md) | How the parts fit together |
| [`docs/evals.md`](docs/evals.md) | The corpus and its metrics |
| [`docs/threat-model.md`](docs/threat-model.md) | Threats, controls and what remains |
| [`docs/roadmap.md`](docs/roadmap.md) | Phases of the project |
| [`docs/decisions/`](docs/decisions) | 12 architecture decision records |
| [`AGENTS.md`](AGENTS.md) | Working rules for contributors, human or AI |

## Current limitations

- Only Python is analysed. A repository without Python is stopped with a message, and in a
  mixed repository only the Python part is covered.
- Dependency upgrades cover exact `==` pins in the root `requirements*.txt` and
  `pyproject.toml`. Lockfiles, version ranges, extras and transitive dependencies are
  reported and left for a person.
- One prompt carries at most ten findings.
- Validation can accept a patch that silences the scanner without closing the hole. Read the
  patch before you approve it, above all for cryptography, TLS and passwords.
- The built-in rewrite for a partial executable path (B607) looks the program up in the caller's
  `PATH`. It silences the scanner, but a changed `PATH` still decides what runs.
- Suppression comments in a repository (`# nosec`, `# nosemgrep`) are respected, so a
  repository can hide a finding from Bandit and Semgrep.
- The dashboard gets its API token from the Vite dev server. A production build needs its
  own way to supply it.
- One backend process is assumed. Queued runs do not survive a restart; paused ones do.

## License

MIT. See [`LICENSE`](LICENSE).
