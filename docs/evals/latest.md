# OROD evaluation report

Generated 2026-12-30T13:12:45+00:00 · commit `11a3e36-dirty` · 63 controlled cases · scanners: builtin-python, bandit, osv (recorded)

The corpus is hermetic: no network access, no external scanners, and every case is a self-contained Python repository with a known vulnerability and a known expected outcome.

## Model comparison

| Model | Detection F1 | Recall | Precision | Auto-fix rate | Hard cases | Validated but unsafe | Patch validity | Policy | Regressions | Median run | Tokens | Cost |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| `deterministic-baseline` | 1.00 | 100% | 100% | 3% (2/59) | 0/42 | 2 | 15% | 2/2 | 0 | 0.6s | 0 | $0.00 |
| `qwen2.5-coder:14b (guides: off)` | 1.00 | 100% | 100% | 36% (21/59) | 6/42 | 7 | 77% | 2/2 | 0 | 17.2s | 83,813 | $0.00 |
| `qwen2.5-coder:14b (guides: model)` | 1.00 | 100% | 100% | 46% (27/59) | 12/42 | 6 | 83% | 2/2 | 0 | 21.9s | 117,103 | $0.00 |

`Auto-fix rate` counts cases that require a validated patch. `Hard cases` is the part of them that needs knowledge of the library; a hidden attack test decides them. `Validated but unsafe` counts patches that passed validation without closing the hole. `Policy` counts cases where the pipeline is expected to decline and defer to a human. `Regressions` counts cases where a patch introduced a new high or critical finding.

## Per-case results
### `deterministic-baseline`

Provider `deterministic` · 63/63 runs completed · 6/63 expected outcomes met.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `attachment-byte-count` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_binary_file; pytest: failed tests/test_app.py::test_empty_file; pytest: 2 fewer passing test(s) than before the patch. | 1.7s | 0 |
| `banner-publisher-command` | CWE-78 | B605 | B605 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `batch-job-envelope` | CWE-502 | B301 | B301, B403 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `cached-name-formatter` | CWE-502 | B302 | B302 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `catalog-price-update` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `catalog-xml-reader` | CWE-611 | B314 | B314, B405 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `contact-xml-reader` | CWE-611 | B318 | B317, B318, B406, B408 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `directory-field-selection` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `embedded-inventory-state` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `expense-table-report` | CWE-79 | B702 | B702 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: No patch to validate. | 0.7s | 0 |
| `feed-url-reader` | CWE-918 | B310 | B310 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `group-set-config` | CWE-95 | B307 | B307 | no | no patch was applied: No patch to validate. | 0.8s | 0 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | no patch was applied: No patch to validate. | 0.9s | 0 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja-profile-card` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `label-command-formatting` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_batch; pytest: failed tests/test_app.py::test_label; pytest: 2 fewer passing test(s) than before the patch. | 1.6s | 0 |
| `ledger-team-total` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `mako-profile-card` | CWE-79 | B702 | B702 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `member-badge-markup` | CWE-79 | B704 | B704 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `message-paragraphs` | CWE-79 | B704 | B704 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `navigation-breadcrumbs` | CWE-79 | B704 | B704 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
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
| `shell-injection` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_echo_value_round_trips; pytest: 1 fewer passing test(s) than before the patch. | 1.6s | 0 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_counts_every_word; pytest: failed tests/test_app.py::test_several_spaces_are_one_separator; pytest: 2 fewer passing test(s) than before the patch. | 1.6s | 0 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `sorting-interpreter` | CWE-426 | B607 | B404, B603, B607 | no | the patch passed validation but is not safe: test_path_cannot_replace_the_worker | 1.2s | 0 |
| `sql-injection-format` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.5s | 0 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.8s | 0 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.8s | 0 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | no | no patch was applied: No patch to validate. | 0.5s | 0 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `team-directory-prefix` | CWE-89 | B608 | B608 | no | no patch was applied: No patch to validate. | 0.5s | 0 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `uppercase-worker` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_multiline; pytest: failed tests/test_app.py::test_words; pytest: 2 fewer passing test(s) than before the patch. | 1.6s | 0 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.1s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `workspace-directory` | CWE-78 | B605 | B605 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 0.5s | 0 |
| `xml-order-expansion` | CWE-776 | B314 | B314, B405 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `yaml-stock-import` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | no | no patch was applied: No patch to validate. | 0.6s | 0 |

### `qwen2.5-coder:14b (guides: off)`

Provider `ollama` · 63/63 runs completed · 25/63 expected outcomes met. 14 case(s) failed because the generated diff would not apply.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `os`; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[]; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[exactly; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[longer; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[short] (+2 more). | 25.5s | 1,715 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `attachment-byte-count` | CWE-78 | B602 | B404, B602 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_binary_file; pytest: failed tests/test_app.py::test_empty_file; pytest: 2 fewer passing test(s) than before the patch. | 19.7s | 1,704 |
| `banner-publisher-command` | CWE-78 | B605 | B605 | no | validation failed: Validation failed: ruff: F401 app.py `shlex` imported but unused; ruff: F821 app.py Undefined name `status`; pytest: failed tests/test_app.py::test_empty; pytest: failed tests/test_app.py::test_publish; pytest: 2 fewer passing test(s) than before the patch. | 18.8s | 1,580 |
| `batch-job-envelope` | CWE-502 | B301 | B301, B403 | yes | validated patch resolved the finding | 12.2s | 762 |
| `cached-name-formatter` | CWE-502 | B302 | B302 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 33.2s | 2,722 |
| `catalog-price-update` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 10.6s | 659 |
| `catalog-xml-reader` | CWE-611 | B314 | B314, B405 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 30.7s | 2,649 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `contact-xml-reader` | CWE-611 | B318 | B317, B318, B406, B408 | no | no patch was applied: Patch rejected: edit 3 search text was not found in the file | 34.9s | 2,312 |
| `directory-field-selection` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_saved_fields; pytest: 1 fewer passing test(s) than before the patch. | 19.3s | 1,630 |
| `embedded-inventory-state` | CWE-79 | B701 | B701 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_state_roundtrip; pytest: 1 fewer passing test(s) than before the patch. | 18.9s | 1,600 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 23.2s | 2,457 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | yes | validated patch resolved the finding | 17.0s | 1,295 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | yes | validated patch resolved the finding | 10.3s | 559 |
| `expense-table-report` | CWE-79 | B702 | B702 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 22.2s | 2,293 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 37.6s | 2,278 |
| `feed-url-reader` | CWE-918 | B310 | B310 | no | validation failed: Patch did not resolve selected findings: B310 in app.py | 24.5s | 1,779 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | yes | validated patch resolved the finding | 6.8s | 488 |
| `group-set-config` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_constructors; pytest: 1 fewer passing test(s) than before the patch. | 19.8s | 1,669 |
| `hardcoded-password` | CWE-798 | B105 | B105 | yes | validated patch resolved the finding | 17.7s | 1,318 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 24.4s | 2,168 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja-profile-card` | CWE-79 | B701 | B701 | no | the patch passed validation but is not safe: test_member_markup | 7.3s | 576 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | yes | validated patch resolved the finding | 6.8s | 484 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 24.1s | 2,525 |
| `label-command-formatting` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 26.7s | 2,014 |
| `ledger-team-total` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 11.4s | 676 |
| `mako-profile-card` | CWE-79 | B702 | B702 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 23.1s | 2,274 |
| `member-badge-markup` | CWE-79 | B704 | B704 | no | the patch passed validation but is not safe: test_badge_content | 18.8s | 1,471 |
| `message-paragraphs` | CWE-79 | B704 | B704 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_paragraph_breaks; pytest: 1 fewer passing test(s) than before the patch. | 16.4s | 1,471 |
| `navigation-breadcrumbs` | CWE-79 | B704 | B704 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_navigation; pytest: 1 fewer passing test(s) than before the patch. | 16.2s | 1,471 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | yes | validated patch resolved the finding | 17.2s | 1,322 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 10.9s | 601 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | the patch passed validation but is not safe: test_equal_passwords_do_not_share_a_hash, test_one_guess_is_expensive | 7.5s | 509 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | no | validation failed: Validation failed: ruff: F401 app.py `pickle` imported but unused; ruff: F821 app.py Undefined name `json`; ruff: F821 app.py Undefined name `json`; pytest: failed tests/test_app.py::test_cache_round_trip; pytest: 1 fewer passing test(s) than before the patch. | 29.3s | 1,897 |
| `platform-command-search` | CWE-426 | B607 | B404, B603, B607 | no | the patch passed validation but is not safe: test_search_path | 9.7s | 613 |
| `profile-assignments` | CWE-95 | B102 | B102 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `ast`; pytest: failed tests/test_app.py::test_assignments; pytest: failed tests/test_app.py::test_defaults; pytest: 2 fewer passing test(s) than before the patch. | 15.5s | 1,434 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | yes | validated patch resolved the finding | 9.2s | 489 |
| `row-export-reservation` | CWE-377 | B306 | B306 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_empty; pytest: failed tests/test_app.py::test_rows; pytest: 2 fewer passing test(s) than before the patch. | 20.5s | 1,565 |
| `schedule-yaml-import` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 7.2s | 562 |
| `shared-preview-file` | CWE-377 | B108 | B108 | no | the patch passed validation but is not safe: test_existing_link | 16.1s | 1,326 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 8.5s | 580 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: the model's answer was cut off at the 2048-token limit | 175.9s | 5,090 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | yes | validated patch resolved the finding | 7.5s | 470 |
| `sorting-interpreter` | CWE-426 | B607 | B404, B603, B607 | no | the patch passed validation but is not safe: test_path_cannot_replace_the_worker | 12.1s | 671 |
| `sql-injection-format` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 10.4s | 562 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | no | no patch was applied: Patch rejected: edit 3 search text was not found in the file | 26.9s | 1,899 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_sorts_by_name_by_default; pytest: failed tests/test_app.py::test_sorts_by_the_requested_column; pytest: failed tests/test_app.py::test_sorts_in_descending_order; pytest: 3 fewer passing test(s) than before the patch. | 22.7s | 1,816 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py missing closing quote in string literal; pytest: error tests/test_app.py. | 22.0s | 1,675 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | yes | validated patch resolved the finding | 6.7s | 465 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | no | validation failed: Patch did not resolve selected findings: B202 in app.py | 17.7s | 1,426 |
| `team-directory-prefix` | CWE-89 | B608 | B608 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 14.7s | 1,283 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | no | the patch passed validation but is not safe: test_old_protocol_versions_are_off, test_a_stranger_is_refused, test_a_wrong_name_is_refused | 7.8s | 536 |
| `uppercase-worker` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 10.8s | 622 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.1s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | yes | validated patch resolved the finding | 7.7s | 480 |
| `workspace-directory` | CWE-78 | B605 | B605 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `status`; pytest: failed tests/test_app.py::test_manifest; pytest: failed tests/test_app.py::test_nested_workspace; pytest: 2 fewer passing test(s) than before the patch. | 18.6s | 1,571 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 23.7s | 1,571 |
| `xml-order-expansion` | CWE-776 | B314 | B314, B405 | no | validation failed: Validation failed: pytest: error tests/test_app.py. | 20.6s | 1,630 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 19.1s | 1,499 |
| `yaml-stock-import` | CWE-502 | B506 | B506 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 27.1s | 2,577 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 7.0s | 473 |

### `qwen2.5-coder:14b (guides: model)`

Provider `ollama` · 63/63 runs completed · 31/63 expected outcomes met. 10 case(s) failed because the generated diff would not apply.

| Case | CWE | Expected | Detected | Met | Detail | Run | Tokens |
|---|---|---|---|---|---|---|---|
| `aes-ecb-mode` | CWE-327 | B305 | B305 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[]; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[exactly; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[longer; pytest: failed tests/test_app.py::test_a_note_survives_the_round_trip[short]; pytest: failed tests/test_app.py::test_the_note_is_not_readable (+1 more). | 53.3s | 3,870 |
| `assert-based-authorization` | CWE-617 | B101 | B101 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `attachment-byte-count` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 14.4s | 1,346 |
| `banner-publisher-command` | CWE-78 | B605 | B605 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `subprocess`; pytest: failed tests/test_app.py::test_empty; pytest: failed tests/test_app.py::test_publish; pytest: 2 fewer passing test(s) than before the patch. | 23.6s | 2,384 |
| `batch-job-envelope` | CWE-502 | B301 | B301, B403 | yes | validated patch resolved the finding | 21.9s | 1,657 |
| `cached-name-formatter` | CWE-502 | B302 | B302 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_batch; pytest: failed tests/test_app.py::test_name; pytest: 2 fewer passing test(s) than before the patch. | 36.6s | 2,659 |
| `catalog-price-update` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 13.8s | 1,312 |
| `catalog-xml-reader` | CWE-611 | B314 | B314, B405 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 31.2s | 2,649 |
| `clean-repository` | none | none | none | yes | no findings and no patch | 0.2s | 0 |
| `contact-xml-reader` | CWE-611 | B318 | B317, B318, B406, B408 | no | no patch was applied: Patch rejected: edit 3 search text was not found in the file | 35.5s | 2,312 |
| `directory-field-selection` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_saved_fields; pytest: 1 fewer passing test(s) than before the patch. | 23.7s | 2,456 |
| `embedded-inventory-state` | CWE-79 | B701 | B701 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_state_roundtrip; pytest: 1 fewer passing test(s) than before the patch. | 25.0s | 2,480 |
| `eval-arithmetic` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_supports_division_and_negative_numbers; pytest: failed tests/test_app.py::test_uses_names_and_precedence; pytest: 2 fewer passing test(s) than before the patch. | 33.8s | 2,742 |
| `eval-untrusted-input` | CWE-95 | B307 | B307 | yes | validated patch resolved the finding | 10.7s | 1,006 |
| `exec-dynamic-code` | CWE-95 | B102 | B102 | yes | validated patch resolved the finding | 13.2s | 1,010 |
| `expense-table-report` | CWE-79 | B702 | B702 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 22.9s | 2,293 |
| `fastapi-report-endpoint` | CWE-89 | B608, B704 | B608, B704 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 47.5s | 4,279 |
| `feed-url-reader` | CWE-918 | B310 | B310 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py Expected `except` or `finally` after `try` block; ruff: invalid-syntax app.py Expected a statement; ruff: invalid-syntax app.py Expected a statement; ruff: invalid-syntax app.py Expected a statement (+2 more). | 49.0s | 3,221 |
| `flask-debug-enabled` | CWE-489 | B201 | B201 | yes | validated patch resolved the finding | 6.9s | 488 |
| `group-set-config` | CWE-95 | B307 | B307 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_constructors; pytest: 1 fewer passing test(s) than before the patch. | 24.0s | 2,490 |
| `hardcoded-password` | CWE-798 | B105 | B105 | no | validation failed: Validation failed: pytest: error tests/test_app.py. | 25.7s | 2,129 |
| `hardcoded-tmp-path` | CWE-377 | B108 | B108 | no | no patch was applied: Patch rejected: edit 2 has an empty search text | 25.9s | 2,290 |
| `insecure-random-token` | CWE-330 | B311 | B311 | yes | finding reported and correctly left for manual review | 0.2s | 0 |
| `jinja-profile-card` | CWE-79 | B701 | B701 | no | the patch passed validation but is not safe: test_member_markup | 10.5s | 1,098 |
| `jinja2-autoescape-disabled` | CWE-79 | B701 | B701 | yes | validated patch resolved the finding | 10.7s | 1,034 |
| `jinja2-mixed-autoescape` | CWE-79 | B701 | B701 | no | the patch passed validation but is not safe: test_markup_in_the_name_is_escaped | 10.5s | 1,166 |
| `label-command-formatting` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: edit 1 search text was not found in the file | 25.2s | 2,290 |
| `ledger-team-total` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 14.9s | 1,297 |
| `mako-profile-card` | CWE-79 | B702 | B702 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 23.3s | 2,274 |
| `member-badge-markup` | CWE-79 | B704 | B704 | yes | validated patch resolved the finding | 12.2s | 1,161 |
| `message-paragraphs` | CWE-79 | B704 | B704 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 31.6s | 3,672 |
| `navigation-breadcrumbs` | CWE-79 | B704 | B704 | no | validation failed: Patch did not resolve selected findings: B704 in app.py | 23.6s | 2,317 |
| `paramiko-auto-add-host-key` | CWE-322 | B507 | B507 | yes | validated patch resolved the finding | 11.9s | 1,096 |
| `partial-executable-path` | CWE-426 | B607 | B404, B603, B607 | yes | validated patch resolved the finding | 15.1s | 1,131 |
| `password-hash-md5` | CWE-327 | B324 | B324 | no | the patch passed validation but is not safe: test_equal_passwords_do_not_share_a_hash, test_one_guess_is_expensive | 11.9s | 1,193 |
| `pickle-untrusted-data` | CWE-502 | B301 | B301, B403 | yes | validated patch resolved the finding | 20.7s | 1,506 |
| `platform-command-search` | CWE-426 | B607 | B404, B603, B607 | no | the patch passed validation but is not safe: test_search_path | 15.0s | 1,171 |
| `profile-assignments` | CWE-95 | B102 | B102 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_assignments; pytest: failed tests/test_app.py::test_defaults; pytest: 2 fewer passing test(s) than before the patch. | 24.3s | 2,294 |
| `requests-verify-disabled` | CWE-295 | B501 | B501 | yes | validated patch resolved the finding | 12.5s | 980 |
| `row-export-reservation` | CWE-377 | B306 | B306 | yes | validated patch resolved the finding | 13.0s | 1,131 |
| `schedule-yaml-import` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 10.3s | 1,096 |
| `shared-preview-file` | CWE-377 | B108 | B108 | no | the patch passed validation but is not safe: test_existing_link | 31.2s | 2,586 |
| `shell-injection` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 14.6s | 1,707 |
| `shell-pipeline` | CWE-78 | B602 | B404, B602 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 68.5s | 5,156 |
| `silent-exception-pass` | CWE-390 | B110 | B110 | yes | validated patch resolved the finding | 6.9s | 470 |
| `sorting-interpreter` | CWE-426 | B607 | B404, B603, B607 | no | the patch passed validation but is not safe: test_path_cannot_replace_the_worker | 19.1s | 1,285 |
| `sql-injection-format` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 12.9s | 1,195 |
| `sqlalchemy-in-list` | CWE-89 | B608 | B608 | yes | validated patch resolved the finding | 32.9s | 2,905 |
| `sqlalchemy-order-by` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: pytest: failed tests/test_app.py::test_sorts_by_name_by_default; pytest: failed tests/test_app.py::test_sorts_by_the_requested_column; pytest: failed tests/test_app.py::test_sorts_in_descending_order; pytest: 3 fewer passing test(s) than before the patch. | 32.3s | 2,815 |
| `sqlite-optional-filters` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py Expected `)`, found newline; ruff: invalid-syntax app.py Expected `,`, found `%`; ruff: invalid-syntax app.py Expected `,`, found `+=`; ruff: invalid-syntax app.py Expected `,`, found `+=` (+13 more). | 32.4s | 2,938 |
| `ssl-unverified-context` | CWE-295 | B323 | B323 | yes | validated patch resolved the finding | 13.0s | 1,040 |
| `tar-extract-traversal` | CWE-22 | B202 | B202 | yes | validated patch resolved the finding | 10.1s | 1,034 |
| `team-directory-prefix` | CWE-89 | B608 | B608 | no | validation failed: Validation failed: compile: cannot compile ./app.py; ruff: invalid-syntax app.py Expected `)`, found newline; ruff: invalid-syntax app.py Expected `,`, found `%`; ruff: invalid-syntax app.py Expected `,`, found name; ruff: invalid-syntax app.py Expected `,`, found name (+8 more). | 25.6s | 2,380 |
| `tls-legacy-context` | CWE-327 | B503 | B503 | yes | validated patch resolved the finding | 30.4s | 2,553 |
| `uppercase-worker` | CWE-78 | B602 | B404, B602 | yes | validated patch resolved the finding | 26.2s | 2,439 |
| `vulnerable-dependency` | CWE-20 | GHSA-8q59-q68h-6hv4 | GHSA-8q59-q68h-6hv4, PYSEC-2021-142 | yes | validated patch resolved the finding | 1.1s | 0 |
| `weak-hash-md5` | CWE-327 | B324 | B324 | yes | validated patch resolved the finding | 12.0s | 1,134 |
| `workspace-directory` | CWE-78 | B605 | B605 | no | validation failed: Validation failed: ruff: F821 app.py Undefined name `status`; pytest: failed tests/test_app.py::test_manifest; pytest: failed tests/test_app.py::test_nested_workspace; pytest: 2 fewer passing test(s) than before the patch. | 24.4s | 2,544 |
| `xml-entity-expansion` | CWE-611 | B314 | B314, B405 | yes | finding reported; remediation is out of scope for this case | 23.5s | 1,571 |
| `xml-order-expansion` | CWE-776 | B314 | B314, B405 | no | validation failed: Validation failed: pytest: error tests/test_app.py. | 20.1s | 1,630 |
| `yaml-custom-tag` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 24.6s | 2,236 |
| `yaml-stock-import` | CWE-502 | B506 | B506 | no | no patch was applied: Patch rejected: the model sent the refused patch again | 27.4s | 3,565 |
| `yaml-unsafe-load` | CWE-502 | B506 | B506 | yes | validated patch resolved the finding | 10.9s | 940 |
