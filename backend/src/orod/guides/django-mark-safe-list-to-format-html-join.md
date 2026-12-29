+++
id = "django-mark-safe-list-to-format-html-join"
title = "Build repeated HTML fragments with Django format_html_join"
cwe_ids = ["CWE-80", "CWE-79"]
rule_ids = ["B703", "B308"]
libraries = ["django"]
sources = ["https://docs.djangoproject.com/en/stable/ref/utils/#django.utils.html.format_html_join"]
version = "Django 3.2+"
+++
When: Code builds repeated HTML elements such as list items or table rows using `"".join(...)` over formatted strings and wraps the result in `mark_safe()`.
Fix: Replace the loop and `mark_safe()` with `django.utils.html.format_html_join(sep, format_string, args_generator)`. Pass a static element template and an iterable of argument tuples; Django escapes every argument before joining the fragments into a `SafeString` that can be nested inside `format_html()`.
Avoid: Passing pre-formatted HTML strings into `"".join()` and wrapping the combined result with `mark_safe()`, which skips escaping of item data.
```python
from django.utils.html import format_html, format_html_join

def render_user_list(names: list[str]) -> str:
    items = format_html_join("\n", "<li>{}</li>", ((n,) for n in names))
    return format_html("<ul>{}</ul>", items)
```
