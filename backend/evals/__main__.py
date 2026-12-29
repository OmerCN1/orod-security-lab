from __future__ import annotations

import argparse
import asyncio
import sys
from datetime import UTC, datetime
from pathlib import Path
from typing import get_args

from evals.gate import suite_drift
from evals.manifest import CASES_ROOT, load_cases
from evals.metrics import EvalReport
from evals.osv_replay import record
from evals.report import git_commit, publish, render_comparison_table, write_report
from evals.runner import DEFAULT_CASE_TIMEOUT_SECONDS, run_suite
from orod.config import GuideMode, Settings

BACKEND_ROOT = Path(__file__).resolve().parents[1]
REPO_ROOT = BACKEND_ROOT.parent
BASELINE_LABEL = "deterministic-baseline"
SCANNERS = ["builtin-python", "bandit", "osv (recorded)"]


def _progress(label: str, index: int, total: int, case_id: str) -> None:
    print(f"  [{label}] {index}/{total} {case_id}", file=sys.stderr, flush=True)


def guide_modes(args: argparse.Namespace) -> list[GuideMode]:
    """The modes named on the command line, otherwise the one the product would use."""
    return args.guides or [Settings().guide_retrieval]


async def _run(args: argparse.Namespace) -> int:
    cases = load_cases(CASES_ROOT, args.case or None, args.tier or None)
    if not cases:
        print("no cases selected", file=sys.stderr)
        return 1

    suites_to_run: list[tuple[str, str, bool, GuideMode]] = []
    if not args.no_baseline:
        suites_to_run.append((BASELINE_LABEL, "deterministic", False, "off"))
    modes = guide_modes(args)
    for model in args.model:
        for mode in modes:
            label = model if len(modes) == 1 else f"{model} (guides: {mode})"
            suites_to_run.append((label, model, True, mode))

    scratch = Path(args.scratch or (BACKEND_ROOT / ".eval-scratch"))
    scratch.mkdir(parents=True, exist_ok=True)

    report = EvalReport(
        generated_at=datetime.now(UTC).isoformat(timespec="seconds"),
        git_commit=git_commit(REPO_ROOT),
        corpus_size=len(cases),
        scanners=SCANNERS,
    )
    for label, model, use_llm, mode in suites_to_run:
        print(f"running suite {label} over {len(cases)} case(s)", file=sys.stderr, flush=True)
        suite = await run_suite(
            label,
            model,
            use_llm,
            cases,
            scratch_root=scratch,
            case_timeout=args.case_timeout,
            command_timeout=args.command_timeout,
            guides=mode,
            progress=_progress,
        )
        if suite.skipped_reason:
            print(f"  skipped: {suite.skipped_reason}", file=sys.stderr, flush=True)
        report.suites.append(suite)

    out_dir = (
        Path(args.out)
        if args.out
        else BACKEND_ROOT / "evals" / "reports" / (report.generated_at.replace(":", "-"))
    )
    json_path, markdown_path = write_report(report, cases, out_dir)
    print(f"\nwrote {json_path}\nwrote {markdown_path}\n", file=sys.stderr)
    print(render_comparison_table(report))

    if args.publish:
        for path in publish(report, cases, REPO_ROOT):
            print(f"published {path}", file=sys.stderr)

    if args.check_baseline:
        drift = suite_drift(report, Path(args.check_baseline), BASELINE_LABEL)
        if drift:
            print("deterministic baseline regressed:", file=sys.stderr)
            for problem in drift:
                print(f"  - {problem}", file=sys.stderr)
            return 1
        print(f"deterministic baseline matches {args.check_baseline}", file=sys.stderr)

    if args.fail_under is not None:
        graded = [s for s in report.suites if not s.skipped_reason and s.label != BASELINE_LABEL]
        below = [s for s in graded if s.totals.outcome_rate < args.fail_under]
        if below:
            names = ", ".join(suite.label for suite in below)
            print(
                f"outcome rate below {args.fail_under:.0%} for: {names}",
                file=sys.stderr,
            )
            return 1
    return 0


def _list(args: argparse.Namespace) -> int:
    del args
    cases = load_cases()
    print(f"{len(cases)} case(s) in {CASES_ROOT}\n")
    for case in cases:
        expected = ", ".join(item.rule_id for item in case.expected_findings) or "none"
        print(
            f"  {case.id:<30} {case.tier:<6} {case.expected_outcome:<14} {case.cwe:<9} {expected}"
        )
    return 0


def _record_osv(args: argparse.Namespace) -> int:
    load_cases(CASES_ROOT, [args.case])  # rejects an unknown case id
    path = asyncio.run(record(args.case, args.pins))
    print(f"wrote {path}", file=sys.stderr)
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m evals",
        description="Replay the controlled vulnerability corpus through the OROD pipeline.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    run = sub.add_parser("run", help="run the corpus and write a report")
    run.add_argument(
        "--model",
        action="append",
        default=[],
        metavar="MODEL",
        help="model to evaluate; repeatable (e.g. qwen2.5-coder:14b, claude-opus-5)",
    )
    run.add_argument(
        "--no-baseline",
        action="store_true",
        help="skip the deterministic codemod baseline suite",
    )
    run.add_argument("--case", action="append", default=[], help="restrict to a case id")
    run.add_argument(
        "--tier", choices=["basic", "hard"], action="append", default=[], help="restrict to a tier"
    )
    run.add_argument(
        "--guides",
        choices=get_args(GuideMode),
        action="append",
        default=[],
        help="how fix guides are found; repeat to compare (default: the product setting)",
    )
    run.add_argument("--out", help="report output directory")
    run.add_argument("--scratch", help="scratch directory for run workspaces")
    run.add_argument(
        "--case-timeout",
        type=float,
        default=DEFAULT_CASE_TIMEOUT_SECONDS,
        help="per-case wall-clock timeout in seconds",
    )
    run.add_argument("--command-timeout", type=int, default=120)
    run.add_argument(
        "--publish",
        action="store_true",
        help="also write docs/evals/latest.* and refresh the README table",
    )
    run.add_argument(
        "--fail-under",
        type=float,
        default=None,
        metavar="RATIO",
        help="exit non-zero if a model suite meets fewer than this share of expected outcomes",
    )
    run.add_argument(
        "--check-baseline",
        metavar="REPORT",
        help=(
            "exit non-zero if the deterministic baseline does worse than in this recorded "
            "report (e.g. ../docs/evals/latest.json)"
        ),
    )
    run.set_defaults(handler=lambda args: asyncio.run(_run(args)))

    listing = sub.add_parser("list", help="list the corpus")
    listing.set_defaults(handler=_list)

    recording = sub.add_parser(
        "record-osv",
        help="record live OSV responses for a case's pinned dependencies (needs network)",
    )
    recording.add_argument("case", help="case id")
    recording.add_argument(
        "pins",
        nargs="+",
        metavar="NAME==VERSION",
        help="every version the pipeline will query: the pins and the versions they move to",
    )
    recording.set_defaults(handler=_record_osv)
    return parser


def main() -> int:
    args = build_parser().parse_args()
    handler = args.handler
    result = handler(args)
    return int(result)


if __name__ == "__main__":
    raise SystemExit(main())
