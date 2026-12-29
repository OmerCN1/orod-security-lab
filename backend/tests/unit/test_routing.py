from orod.domain.models import Confidence, Finding, FindingSource, Severity
from orod.graph.routing import (
    after_review,
    after_security,
    after_validation,
    is_actionable_finding,
)


def finding(rule_id: str, severity: Severity, source: FindingSource) -> Finding:
    return Finding(
        id=rule_id,
        source=source,
        rule_id=rule_id,
        severity=severity,
        confidence=Confidence.HIGH,
        title=rule_id,
        message=rule_id,
    )


def test_actionable_finding_policy_keeps_fixable_low_findings() -> None:
    assert is_actionable_finding(finding("B607", Severity.LOW, FindingSource.BANDIT))
    assert not is_actionable_finding(finding("B311", Severity.LOW, FindingSource.BANDIT))
    assert not is_actionable_finding(finding("B603", Severity.LOW, FindingSource.BANDIT))
    assert is_actionable_finding(finding("B404", Severity.MEDIUM, FindingSource.BANDIT))
    assert not is_actionable_finding(finding("note", Severity.INFO, FindingSource.LLM))


def test_security_skips_patch_flow_without_actionable_findings() -> None:
    assert after_security({"selected_finding_ids": []}) == "complete"
    assert after_security({"selected_finding_ids": ["finding-id"]}) == "developer"


def test_validation_keeps_the_repair_budget_then_hands_off_to_review() -> None:
    refused = {"patch": {"unified_diff": "x"}, "validation": {"passed": False}}
    unusable = {"patch": None, "errors": ["bad diff"]}

    assert after_validation({"patch": None}, 3) == "review"
    assert after_validation({**refused, "validation": {"passed": True}}, 3) == "review"
    for state in (refused, unusable):
        routes = [after_validation({**state, "attempt": n}, 3) for n in (1, 2, 3)]  # type: ignore[typeddict-item]
        assert routes == ["developer", "developer", "review"]
        assert after_validation({**state, "attempt": 1}, 1) == "review"  # type: ignore[typeddict-item]


def test_an_untrusted_run_does_not_spend_a_repair_attempt() -> None:
    # Validation refuses every patch without consent; regenerating cannot change that.
    state = {
        "trusted": False,
        "patch": {"unified_diff": "x"},
        "validation": {"passed": False},
        "attempt": 1,
    }
    assert after_validation(state, 3) == "review"  # type: ignore[arg-type]
    assert after_validation({**state, "trusted": True}, 3) == "developer"  # type: ignore[arg-type]


def test_review_applies_the_decision() -> None:
    passed = {"validation": {"passed": True}}
    assert after_review({**passed, "review_decision": "approve"}) == "publish"
    assert after_review({**passed, "review_decision": "reject"}) == "complete"
    assert after_review({**passed, "review_decision": "regenerate"}) == "developer"


def test_approval_cannot_publish_an_unvalidated_patch() -> None:
    """Second gate on the invariant that a failed validation never opens a pull request."""
    failed = {"validation": {"passed": False}, "review_decision": "approve"}
    assert after_review(failed) == "complete"
    assert after_review({"review_decision": "approve"}) == "complete"


def test_missing_decision_completes_rather_than_publishing() -> None:
    assert after_review({"validation": {"passed": True}}) == "complete"
