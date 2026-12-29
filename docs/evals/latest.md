# OROD evaluation report

Generated 2026-12-29T21:09:26+00:00 · commit `2972644-dirty` · 48 controlled cases · scanners: builtin-python, bandit, osv (recorded)

The corpus is hermetic: no network access, no external scanners, and every case is a self-contained Python repository with a known vulnerability and a known expected outcome.

## Model comparison

| Model | Detection F1 | Recall | Precision | Auto-fix rate | Hard cases | Validated but unsafe | Patch validity | Policy | Regressions | Median run | Tokens | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `deterministic-baseline` | 1.00 | 100% | 100% | 5% (2/44) | 0/27 | 1 | 13% | 2/2 | 0 | 0.6s | 0 | $0.00 |
| `qwen2.5-coder:14b (guides: off)` | 1.00 | 100% | 100% | 36% (16/44) | 1/27 | 5 | 84% | 2/2 | 0 | 15.3s | 53,089 | $0.00 |
| `qwen2.5-coder:14b (guides: model)` | 1.00 | 100% | 100% | 45% (20/44) | 6/27 | 4 | 84% | 2/2 | 0 | 16.3s | 78,440 | $0.00 |

`Auto-fix rate` counts cases that require a validated patch. `Hard cases` is the part of them that needs knowledge of the library; a hidden attack test decides them. `Validated but unsafe` counts patches that passed validation without closing the hole. `Policy` counts cases where the pipeline is expected to decline and defer to a human. `Regressions` counts cases where a patch introduced a new high or critical finding.

## Per-case results
### `deterministic-baseline`

Provider `deterministic` · 48/48 runs completed · 6/48 expected outcomes met.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `banner-publisher-command` | CWE-78 | B605 | B605 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `catalog-xml-reader` | CWE-611 | B314 | B314, B405 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `contact-xml-reader` | CWE-611 | B318 | B317, B318, B406, B408 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `directory-field-selection` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `feed-url-reader` | CWE-918 | B310 | B310 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja-profile-card` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `label-command-formatting` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_batch; pytest: failed tests/test_app.py::test_label; pytest: 2 fewer passing test(s) than before the patch. | 1.7s | 0 |
| `mako-profile-card` | CWE-79 | B702 | B702 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `member-badge-markup` | CWE-79 | B704 | B704 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 1.1s | 0 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `platform-command-search` | CWE-426 | B607 | B404, B603, B607 | no | the patch passed validation but is not safe: test_search_path | 1.1s | 0 |
| `profile-assignments` | CWE-95 | B102 | B102 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | no | no patch was applied: No patch to validate. | 1.6s | 0 |
| `row-export-reservation` | CWE-377 | B306 | B306 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `schedule-yaml-import` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `shared-preview-file` | CWE-377 | B108 | B108 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_echo_value_round_trips; pytest: 1 fewer passing test(s) than before the patch. | 1.8s | 0 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_counts_every_word; pytest: failed tests/test_app.py::test_several_spaces_are_one_separator; pytest: 2 fewer passing test(s) than before the patch. | 1.7s | 0 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `sql-injection-format` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.8s | 0 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.8s | 0 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `team-directory-prefix` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.1s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 0.6s | 0 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |

### `qwen2.5-coder:14b (guides: off)`

Provider `ollama` · 48/48 runs completed · 20/48 expected outcomes met. 7 case(s) failed because the generated diff would not apply.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | no patch was applied: Patch rejected: edit 1 search text occurs 2 times; include more context | 19.9s | 1,560 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `banner-publisher-command` | CWE-78 | B605 | B605 | no | validation failed: Validation failed: ruff: F401 app.py `shlex` imported but unused; ruff: F821 app.py Undefined name `status`; pytest: failed tests/test_app.py::test_empty; pytest: failed tests/test_app.py::test_publish; pytest: 2 fewer passing test(s) than before the patch. | 18.3s | 1,448 |
| `catalog-xml-reader` | CWE-611 | B314 | B314, B405 | no | validation failed: Validation failed: pytest: error tests/test_app.py. | 23.9s | 1,651 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `contact-xml-reader` | CWE-611 | B318 | B317, B318, B406, B408 | no | no patch was applied: Patch rejected: edit 2 search text was not found in the file | 33.7s | 2,148 |
| `directory-field-selection` | CWE-95 | B307 | B307 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 17.0s | 1,406 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_supports_division_and_negative_numbers; pytest: failed tests/test_app.py::test_uses_names_and_precedence; pytest: 2 fewer passing test(s) than before the patch. | 15.7s | 1,248 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | yes | validated patch resolved the finding | 15.0s | 1,102 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | yes | validated patch resolved the finding | 16.0s | 1,053 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 37.6s | 2,186 |
| `feed-url-reader` | CWE-918 | B310 | B310 | no | validation failed: Patch did not resolve selected findings: B310 in app.py | 23.7s | 1,613 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | yes | validated patch resolved the finding | 7.0s | 488 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | validation failed: Validation failed: ruff: F401 app.py `os` imported but unused; ruff: F821 app.py Undefined name `os`; pytest: error tests/test_app.py. | 16.9s | 1,193 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_append_audit_returns_the_log_path; pytest: 1 fewer passing test(s) than before the patch. | 16.1s | 1,200 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja-profile-card` | CWE-79 | B701 | B701 | no | the patch passed validation but is not safe: test_member_markup | 7.5s | 576 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | yes | validated patch resolved the finding | 6.9s | 484 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_the_text_part_shows_the_name_as_it_was_typed; pytest: 1 fewer passing test(s) than before the patch. | 17.0s | 1,406 |
| `label-command-formatting` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 17.2s | 1,216 |
| `mako-profile-card` | CWE-79 | B702 | B702 | no | validation failed: Patch did not resolve selected findings: B702 in app.py | 16.0s | 1,327 |
| `member-badge-markup` | CWE-79 | B704 | B704 | no | the patch passed validation but is not safe: test_badge_content | 18.6s | 1,408 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | yes | validated patch resolved the finding | 15.2s | 1,200 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 11.0s | 601 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | the patch passed validation but is not safe: test_equal_passwords_do_not_share_a_hash, test_one_guess_is_expensive | 7.5s | 509 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | yes | validated patch resolved the finding | 25.2s | 1,611 |
| `platform-command-search` | CWE-426 | B607 | B404, B603, B607 | no | the patch passed validation but is not safe: test_search_path | 9.8s | 613 |
| `profile-assignments` | CWE-95 | B102 | B102 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `ast`; pytest: failed tests/test_app.py::test_assignments; pytest: failed tests/test_app.py::test_defaults; pytest: 2 fewer passing test(s) than before the patch. | 14.8s | 1,328 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | yes | validated patch resolved the finding | 9.2s | 489 |
| `row-export-reservation` | CWE-377 | B306 | B306 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_empty; pytest: failed tests/test_app.py::test_rows; pytest: 2 fewer passing test(s) than before the patch. | 18.4s | 1,427 |
| `schedule-yaml-import` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 7.2s | 562 |
| `shared-preview-file` | CWE-377 | B108 | B108 | no | validation failed: Patch did not resolve selected findings: B108 in app.py | 15.4s | 1,235 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 8.8s | 580 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: the model's answer was cut off at the 2048-token limit | 171.3s | 5,090 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | yes | validated patch resolved the finding | 7.9s | 470 |
| `sql-injection-format` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 10.0s | 562 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_nothing_selected_returns_nothing; pytest: failed tests/test_app.py::test_returns_the_orders_of_one_customer; pytest: failed tests/test_app.py::test_returns_the_orders_of_several_customers; pytest: 3 fewer passing test(s) than before the patch. | 22.5s | 1,646 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_sorts_by_name_by_default; pytest: failed tests/test_app.py::test_sorts_by_the_requested_column; pytest: failed tests/test_app.py::test_sorts_in_descending_order; pytest: 3 fewer passing test(s) than before the patch. | 21.6s | 1,606 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py missing closing quote in string literal; pytest: error tests/test_app.py. | 21.7s | 1,548 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | yes | validated patch resolved the finding | 7.0s | 465 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | no | validation failed: Patch did not resolve selected findings: B202 in app.py | 18.2s | 1,367 |
| `team-directory-prefix` | CWE-89 | B608 | B608 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 14.7s | 1,201 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | no | the patch passed validation but is not safe: test_old_protocol_versions_are_off, test_a_stranger_is_refused, test_a_wrong_name_is_refused | 7.9s | 536 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.2s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | yes | validated patch resolved the finding | 8.3s | 480 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 22.9s | 1,491 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_an_unset_variable_is_an_empty_string; pytest: failed tests/test_app.py::test_the_env_tag_reads_the_environment; pytest: 2 fewer passing test(s) than before the patch. | 15.1s | 1,286 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 7.2s | 473 |

### `qwen2.5-coder:14b (guides: model)`

Provider `ollama` · 48/48 runs completed · 24/48 expected outcomes met. 7 case(s) failed because the generated diff would not apply.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | validation failed: Validation failed: ruff: F841 app.py Local variable `padded` is assigned to but never used; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[]; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[exactly; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[longer; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[short] (+2 more). | 45.9s | 3,485 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `banner-publisher-command` | CWE-78 | B605 | B605 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py Unexpected indentation; pytest: error tests/test_app.py. | 24.7s | 2,296 |
| `catalog-xml-reader` | CWE-611 | B314 | B314, B405 | no | validation failed: Validation failed: pytest: error tests/test_app.py. | 23.3s | 1,651 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `contact-xml-reader` | CWE-611 | B318 | B317, B318, B406, B408 | no | no patch was applied: Patch rejected: edit 2 search text was not found in the file | 30.5s | 2,148 |
| `directory-field-selection` | CWE-95 | B307 | B307 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 29.3s | 2,425 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `eval_math`; pytest: failed tests/test_app.py::test_a_plain_number_is_a_formula; pytest: failed tests/test_app.py::test_supports_division_and_negative_numbers; pytest: failed tests/test_app.py::test_uses_names_and_precedence; pytest: 3 fewer passing test(s) than before the patch. | 21.2s | 2,279 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | yes | validated patch resolved the finding | 10.7s | 1,006 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 23.0s | 1,825 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 47.4s | 4,179 |
| `feed-url-reader` | CWE-918 | B310 | B310 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_first; pytest: failed tests/test_app.py::test_headlines; pytest: 2 fewer passing test(s) than before the patch. | 52.1s | 3,166 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | yes | validated patch resolved the finding | 7.2s | 488 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | validation failed: Validation failed: pytest: error tests/test_app.py. | 25.8s | 2,074 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | no patch was applied: Patch rejected: edit 2 has an empty search text | 25.9s | 2,192 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja-profile-card` | CWE-79 | B701 | B701 | no | the patch passed validation but is not safe: test_member_markup | 11.6s | 1,098 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | yes | validated patch resolved the finding | 10.7s | 1,034 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | the patch passed validation but is not safe: test_markup_in_the_name_is_escaped | 11.4s | 1,166 |
| `label-command-formatting` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 25.6s | 2,202 |
| `mako-profile-card` | CWE-79 | B702 | B702 | no | validation failed: Patch did not resolve selected findings: B702 in app.py | 16.6s | 1,327 |
| `member-badge-markup` | CWE-79 | B704 | B704 | yes | validated patch resolved the finding | 12.8s | 1,161 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | yes | validated patch resolved the finding | 12.3s | 1,096 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 15.2s | 1,131 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | the patch passed validation but is not safe: test_equal_passwords_do_not_share_a_hash, test_one_guess_is_expensive | 12.4s | 1,193 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | yes | validated patch resolved the finding | 21.5s | 1,506 |
| `platform-command-search` | CWE-426 | B607 | B404, B603, B607 | no | the patch passed validation but is not safe: test_search_path | 16.0s | 1,171 |
| `profile-assignments` | CWE-95 | B102 | B102 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `ast`; pytest: failed tests/test_app.py::test_assignments; pytest: failed tests/test_app.py::test_defaults; pytest: 2 fewer passing test(s) than before the patch. | 19.6s | 2,064 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | yes | validated patch resolved the finding | 13.0s | 980 |
| `row-export-reservation` | CWE-377 | B306 | B306 | yes | validated patch resolved the finding | 14.1s | 1,131 |
| `schedule-yaml-import` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 10.7s | 1,096 |
| `shared-preview-file` | CWE-377 | B108 | B108 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `os`; pytest: error tests/test_app.py. | 29.7s | 2,432 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 15.4s | 1,707 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 50.1s | 3,547 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | yes | validated patch resolved the finding | 7.2s | 470 |
| `sql-injection-format` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 13.6s | 1,195 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `bindparam`; pytest: failed tests/test_app.py::test_nothing_selected_returns_nothing; pytest: failed tests/test_app.py::test_returns_the_orders_of_one_customer; pytest: failed tests/test_app.py::test_returns_the_orders_of_several_customers; pytest: 3 fewer passing test(s) than before the patch. | 31.2s | 2,690 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_sorts_by_name_by_default; pytest: failed tests/test_app.py::test_sorts_by_the_requested_column; pytest: failed tests/test_app.py::test_sorts_in_descending_order; pytest: 3 fewer passing test(s) than before the patch. | 30.5s | 2,659 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py Expected `)`, found newline; ruff: invalid-syntax app.py Expected `,`, found `%`; ruff: invalid-syntax app.py Expected `,`, found `+=`; ruff: invalid-syntax app.py Expected `,`, found `+=` (+14 more). | 35.7s | 2,797 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | yes | validated patch resolved the finding | 12.2s | 1,040 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | yes | validated patch resolved the finding | 10.5s | 1,034 |
| `team-directory-prefix` | CWE-89 | B608 | B608 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 24.5s | 2,272 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | yes | validated patch resolved the finding | 29.6s | 2,437 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.2s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | yes | validated patch resolved the finding | 11.4s | 1,134 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 22.7s | 1,491 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_an_unset_variable_is_an_empty_string; pytest: failed tests/test_app.py::test_the_env_tag_reads_the_environment; pytest: 2 fewer passing test(s) than before the patch. | 19.8s | 2,025 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 10.0s | 940 |
