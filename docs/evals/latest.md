# OROD evaluation report

Generated 2026-12-29T18:01:01+00:00 · commit `e729f4f-dirty` · 33 controlled cases · scanners: builtin-python, bandit, osv (recorded)

The corpus is hermetic: no network access, no external scanners, and every case is a self-contained Python repository with a known vulnerability and a known expected outcome.

## Model comparison

| Model | Detection F1 | Recall | Precision | Auto-fix rate | Hard cases | Validated but unsafe | Patch validity | Policy | Regressions | Median run | Tokens | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `deterministic-baseline` | 1.00 | 100% | 100% | 7% (2/29) | 0/12 | 0 | 13% | 2/2 | 0 | 0.7s | 0 | $0.00 |
| `qwen2.5-coder:14b (guides: off)` | 1.00 | 100% | 100% | 52% (15/29) | 0/12 | 2 | 90% | 2/2 | 0 | 15.5s | 33,930 | $0.00 |
| `qwen2.5-coder:14b (guides: rule)` | 1.00 | 100% | 100% | 52% (15/29) | 1/12 | 2 | 90% | 2/2 | 0 | 13.1s | 52,056 | $0.00 |
| `qwen2.5-coder:14b (guides: model)` | 1.00 | 100% | 100% | 55% (16/29) | 2/12 | 1 | 87% | 2/2 | 0 | 14.6s | 53,884 | $0.00 |

`Auto-fix rate` counts cases that require a validated patch. `Hard cases` is the part of them that needs knowledge of the library; a hidden attack test decides them. `Validated but unsafe` counts patches that passed validation without closing the hole. `Policy` counts cases where the pipeline is expected to decline and defer to a human. `Regressions` counts cases where a patch introduced a new high or critical finding.

## Per-case results
### `deterministic-baseline`

Provider `deterministic` · 33/33 runs completed · 6/33 expected outcomes met.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: No patch to validate. | 0.8s | 0 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 1.3s | 0 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | no | no patch was applied: No patch to validate. | 2.1s | 0 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_echo_value_round_trips; pytest: 1 fewer passing test(s) than before the patch. | 1.8s | 0 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_counts_every_word; pytest: failed tests/test_app.py::test_several_spaces_are_one_separator; pytest: 2 fewer passing test(s) than before the patch. | 1.9s | 0 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `sql-injection-format` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.9s | 0 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.9s | 0 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.3s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 0.6s | 0 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |

### `qwen2.5-coder:14b (guides: off)`

Provider `ollama` · 33/33 runs completed · 19/33 expected outcomes met. 3 case(s) failed because the generated diff would not apply.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | no patch was applied: Patch rejected: edit 1 search text occurs 2 times; include more context | 21.3s | 1,560 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_supports_division_and_negative_numbers; pytest: failed tests/test_app.py::test_uses_names_and_precedence; pytest: 2 fewer passing test(s) than before the patch. | 17.1s | 1,248 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | yes | validated patch resolved the finding | 15.7s | 1,102 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | yes | validated patch resolved the finding | 16.7s | 1,053 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 40.9s | 2,186 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | yes | validated patch resolved the finding | 7.9s | 488 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | validation failed: Validation failed: ruff: F401 app.py `os` imported but unused; ruff: F821 app.py Undefined name `os`; pytest: error tests/test_app.py. | 17.7s | 1,193 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_append_audit_returns_the_log_path; pytest: 1 fewer passing test(s) than before the patch. | 16.8s | 1,200 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | yes | validated patch resolved the finding | 7.3s | 484 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_the_text_part_shows_the_name_as_it_was_typed; pytest: 1 fewer passing test(s) than before the patch. | 17.9s | 1,406 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | yes | validated patch resolved the finding | 16.0s | 1,200 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 12.0s | 601 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | the patch passed validation but is not safe: test_equal_passwords_do_not_share_a_hash, test_one_guess_is_expensive | 8.2s | 509 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | yes | validated patch resolved the finding | 27.3s | 1,611 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | yes | validated patch resolved the finding | 9.7s | 489 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 9.2s | 580 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: the model's answer was cut off at the 2048-token limit | 183.4s | 5,090 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | yes | validated patch resolved the finding | 8.3s | 470 |
| `sql-injection-format` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 11.0s | 562 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_nothing_selected_returns_nothing; pytest: failed tests/test_app.py::test_returns_the_orders_of_one_customer; pytest: failed tests/test_app.py::test_returns_the_orders_of_several_customers; pytest: 3 fewer passing test(s) than before the patch. | 24.7s | 1,646 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_sorts_by_name_by_default; pytest: failed tests/test_app.py::test_sorts_by_the_requested_column; pytest: failed tests/test_app.py::test_sorts_in_descending_order; pytest: 3 fewer passing test(s) than before the patch. | 23.1s | 1,606 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py missing closing quote in string literal; pytest: error tests/test_app.py. | 22.4s | 1,548 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | yes | validated patch resolved the finding | 7.5s | 465 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | no | validation failed: Patch did not resolve selected findings: B202 in app.py | 18.5s | 1,367 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | no | the patch passed validation but is not safe: test_old_protocol_versions_are_off, test_a_stranger_is_refused, test_a_wrong_name_is_refused | 8.1s | 536 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.3s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | yes | validated patch resolved the finding | 8.1s | 480 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 23.4s | 1,491 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_an_unset_variable_is_an_empty_string; pytest: failed tests/test_app.py::test_the_env_tag_reads_the_environment; pytest: 2 fewer passing test(s) than before the patch. | 15.5s | 1,286 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 7.8s | 473 |

### `qwen2.5-coder:14b (guides: rule)`

Provider `ollama` · 33/33 runs completed · 19/33 expected outcomes met. 3 case(s) failed because the generated diff would not apply.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py Unexpected indentation; ruff: invalid-syntax app.py Unexpected indentation; pytest: error tests/test_app.py. | 43.0s | 3,253 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `eval_math`; pytest: failed tests/test_app.py::test_a_plain_number_is_a_formula; pytest: failed tests/test_app.py::test_supports_division_and_negative_numbers; pytest: failed tests/test_app.py::test_uses_names_and_precedence; pytest: 3 fewer passing test(s) than before the patch. | 21.8s | 2,363 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | yes | validated patch resolved the finding | 11.5s | 1,039 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 21.4s | 1,627 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: Patch rejected: edit 2 search text was not found in the file | 59.1s | 4,321 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | yes | validated patch resolved the finding | 6.8s | 488 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_connection_string_shape; pytest: 1 fewer passing test(s) than before the patch. | 36.6s | 2,586 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `os`; ruff: F821 app.py Undefined name `state_file_path`; pytest: error tests/test_app.py. | 36.1s | 2,667 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | yes | validated patch resolved the finding | 10.9s | 963 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | the patch passed validation but is not safe: test_markup_in_the_name_is_escaped | 12.8s | 1,077 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | yes | validated patch resolved the finding | 11.5s | 875 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 15.1s | 920 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | the patch passed validation but is not safe: test_equal_passwords_do_not_share_a_hash, test_one_guess_is_expensive | 12.5s | 1,015 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | yes | validated patch resolved the finding | 20.5s | 1,296 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | yes | validated patch resolved the finding | 13.1s | 992 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 12.5s | 1,112 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 112.3s | 4,410 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | yes | validated patch resolved the finding | 8.2s | 470 |
| `sql-injection-format` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 13.9s | 1,117 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `bindparam`; pytest: failed tests/test_app.py::test_nothing_selected_returns_nothing; pytest: failed tests/test_app.py::test_returns_the_orders_of_one_customer; pytest: failed tests/test_app.py::test_returns_the_orders_of_several_customers; pytest: 3 fewer passing test(s) than before the patch. | 32.8s | 2,793 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py Unexpected indentation; pytest: error tests/test_app.py. | 42.6s | 3,051 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py missing closing quote in string literal; pytest: error tests/test_app.py. | 45.4s | 3,092 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | yes | validated patch resolved the finding | 11.0s | 822 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | yes | validated patch resolved the finding | 9.1s | 800 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_the_private_authority_is_loaded; pytest: 1 fewer passing test(s) than before the patch. | 33.9s | 2,703 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.2s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | yes | validated patch resolved the finding | 10.7s | 972 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 25.0s | 1,972 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_an_unset_variable_is_an_empty_string; pytest: failed tests/test_app.py::test_the_env_tag_reads_the_environment; pytest: 2 fewer passing test(s) than before the patch. | 21.2s | 2,288 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 10.2s | 972 |

### `qwen2.5-coder:14b (guides: model)`

Provider `ollama` · 33/33 runs completed · 20/33 expected outcomes met. 4 case(s) failed because the generated diff would not apply.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | validation failed: Validation failed: ruff: F841 app.py Local variable `padded` is assigned to but never used; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[]; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[exactly; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[longer; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[short] (+2 more). | 48.1s | 3,485 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `eval_math`; pytest: failed tests/test_app.py::test_a_plain_number_is_a_formula; pytest: failed tests/test_app.py::test_supports_division_and_negative_numbers; pytest: failed tests/test_app.py::test_uses_names_and_precedence; pytest: 3 fewer passing test(s) than before the patch. | 22.6s | 2,279 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | yes | validated patch resolved the finding | 11.8s | 1,006 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 23.1s | 1,825 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 51.4s | 4,273 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | yes | validated patch resolved the finding | 7.5s | 488 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | validation failed: Validation failed: pytest: error tests/test_app.py. | 27.2s | 2,074 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | no patch was applied: Patch rejected: edit 2 has an empty search text | 27.3s | 2,192 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | yes | validated patch resolved the finding | 12.2s | 1,034 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | the patch passed validation but is not safe: test_markup_in_the_name_is_escaped | 11.3s | 1,166 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | yes | validated patch resolved the finding | 12.6s | 1,096 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 15.8s | 1,131 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | validation failed: Validation failed: pytest: error tests/test_app.py. | 38.7s | 2,733 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | yes | validated patch resolved the finding | 21.5s | 1,506 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | yes | validated patch resolved the finding | 13.9s | 1,040 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 14.6s | 1,707 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 48.9s | 3,547 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | yes | validated patch resolved the finding | 6.9s | 470 |
| `sql-injection-format` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 13.4s | 1,289 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `bindparam`; pytest: failed tests/test_app.py::test_nothing_selected_returns_nothing; pytest: failed tests/test_app.py::test_returns_the_orders_of_one_customer; pytest: failed tests/test_app.py::test_returns_the_orders_of_several_customers; pytest: 3 fewer passing test(s) than before the patch. | 27.0s | 2,742 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_sorts_by_name_by_default; pytest: failed tests/test_app.py::test_sorts_by_the_requested_column; pytest: failed tests/test_app.py::test_sorts_in_descending_order; pytest: 3 fewer passing test(s) than before the patch. | 29.4s | 2,711 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py Expected `)`, found newline; ruff: invalid-syntax app.py Expected `,`, found `%`; ruff: invalid-syntax app.py Expected `,`, found `+=`; ruff: invalid-syntax app.py Expected `,`, found `+=` (+14 more). | 35.5s | 2,891 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | yes | validated patch resolved the finding | 11.8s | 1,040 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | yes | validated patch resolved the finding | 10.1s | 1,034 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | yes | validated patch resolved the finding | 26.7s | 2,437 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.1s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | yes | validated patch resolved the finding | 9.9s | 1,198 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 22.2s | 2,415 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_an_unset_variable_is_an_empty_string; pytest: failed tests/test_app.py::test_the_env_tag_reads_the_environment; pytest: 2 fewer passing test(s) than before the patch. | 16.2s | 2,080 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 8.9s | 995 |
