from __future__ import annotations

from typing import Any, TypedDict


class TeamState(TypedDict, total=False):
    run_id: str
    repository_url: str
    base_branch: str | None
    trusted: bool
    model: str | None
    workspace_path: str
    phase: str
    repository_summary: dict[str, Any]
    dependencies: list[dict[str, Any]]
    findings: list[dict[str, Any]]
    selected_finding_ids: list[str]
    scan_complete: bool
    failed_scanners: list[str]
    validation_baseline: dict[str, Any] | None
    patch: dict[str, Any] | None
    validation: dict[str, Any] | None
    pull_request: dict[str, Any] | None
    errors: list[str]
    # Set while the last attempt ended because no model answered.
    model_error: str | None
    # What the interrupted attempt was meant to repair, kept for the next try.
    previous_error: str | None
    # What to tell the model about an unusable proposal. It can quote the repository, so it
    # is kept in the checkpoint like the diffs, but never put into an event.
    repair_hint: str | None
    # Digest of the model's last edits until they pass, to notice a refused patch sent again.
    refused_edits: str | None
    # The model that answered last, so a repair does not start with one that is down.
    active_model: str | None
    attempt: int
    review_decision: str | None
    reviewer_feedback: str | None
    revision_count: int
    started_at: str
