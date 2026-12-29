# OROD evaluation report

Generated 2026-12-29T14:06:31+00:00 · commit `46db647-dirty` · 33 controlled cases · scanners: builtin-python, bandit, osv (recorded)

The corpus is hermetic: no network access, no external scanners, and every case is a self-contained Python repository with a known vulnerability and a known expected outcome.

## Model comparison

| Model | Detection F1 | Recall | Precision | Auto-fix rate | Hard cases | Validated but unsafe | Patch validity | Policy | Regressions | Median run | Tokens | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `deterministic-baseline` | 1.00 | 100% | 100% | 7% (2/29) | 0/12 | 0 | 13% | 2/2 | 0 | 0.6s | 0 | $0.00 |
| `qwen2.5-coder:14b` | 1.00 | 100% | 100% | 52% (15/29) | 0/12 | 2 | 93% | 2/2 | 0 | 16.0s | 28,840 | $0.00 |

`Auto-fix rate` counts cases that require a validated patch. `Hard cases` is the part of them that needs knowledge of the library; a hidden attack test decides them. `Validated but unsafe` counts patches that passed validation without closing the hole. `Policy` counts cases where the pipeline is expected to decline and defer to a human. `Regressions` counts cases where a patch introduced a new high or critical finding.

## Per-case results
### `deterministic-baseline`

Provider `deterministic` · 33/33 runs completed · 6/33 expected outcomes met.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 1.2s | 0 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | no | no patch was applied: No patch to validate. | 1.6s | 0 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_echo_value_round_trips; pytest: 1 fewer passing test(s) than before the patch. | 1.8s | 0 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_counts_every_word; pytest: failed tests/test_app.py::test_several_spaces_are_one_separator; pytest: 2 fewer passing test(s) than before the patch. | 1.8s | 0 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `sql-injection-format` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.9s | 0 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.8s | 0 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.3s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 0.7s | 0 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |

### `qwen2.5-coder:14b`

Provider `ollama` · 33/33 runs completed · 19/33 expected outcomes met. 2 case(s) failed because the generated diff would not apply.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | no patch was applied: Patch rejected: edit 1 search text occurs 2 times; include more context | 16.6s | 1,560 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_supports_division_and_negative_numbers; pytest: failed tests/test_app.py::test_uses_names_and_precedence; pytest: 2 fewer passing test(s) than before the patch. | 15.7s | 1,248 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | yes | validated patch resolved the finding | 16.9s | 1,102 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | yes | validated patch resolved the finding | 17.8s | 1,053 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 41.3s | 2,186 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | yes | validated patch resolved the finding | 15.9s | 488 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | validation failed: Validation failed: ruff: F401 app.py `os` imported but unused; ruff: F821 app.py Undefined name `os`; pytest: error tests/test_app.py. | 29.3s | 1,193 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_append_audit_returns_the_log_path; pytest: 1 fewer passing test(s) than before the patch. | 28.1s | 1,200 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.8s | 0 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | yes | validated patch resolved the finding | 13.1s | 484 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_the_text_part_shows_the_name_as_it_was_typed; pytest: 1 fewer passing test(s) than before the patch. | 26.8s | 1,406 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | yes | validated patch resolved the finding | 25.0s | 1,200 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 16.0s | 601 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | the patch passed validation but is not safe: test_equal_passwords_do_not_share_a_hash, test_one_guess_is_expensive | 10.0s | 509 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | yes | validated patch resolved the finding | 27.5s | 1,611 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | yes | validated patch resolved the finding | 9.4s | 489 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 9.1s | 580 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | no patch was produced | 180.9s | 0 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | yes | validated patch resolved the finding | 7.3s | 470 |
| `sql-injection-format` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 10.2s | 562 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_nothing_selected_returns_nothing; pytest: failed tests/test_app.py::test_returns_the_orders_of_one_customer; pytest: failed tests/test_app.py::test_returns_the_orders_of_several_customers; pytest: 3 fewer passing test(s) than before the patch. | 23.0s | 1,646 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_sorts_by_name_by_default; pytest: failed tests/test_app.py::test_sorts_by_the_requested_column; pytest: failed tests/test_app.py::test_sorts_in_descending_order; pytest: 3 fewer passing test(s) than before the patch. | 21.3s | 1,606 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py missing closing quote in string literal; pytest: error tests/test_app.py. | 21.9s | 1,548 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | yes | validated patch resolved the finding | 6.8s | 465 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | no | validation failed: Patch did not resolve selected findings: B202 in app.py | 18.1s | 1,367 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | no | the patch passed validation but is not safe: test_old_protocol_versions_are_off, test_a_stranger_is_refused, test_a_wrong_name_is_refused | 8.4s | 536 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.3s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | yes | validated patch resolved the finding | 8.0s | 480 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 23.5s | 1,491 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_an_unset_variable_is_an_empty_string; pytest: failed tests/test_app.py::test_the_env_tag_reads_the_environment; pytest: 2 fewer passing test(s) than before the patch. | 16.1s | 1,286 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 7.6s | 473 |
