+++
id = "django-mark-safe-to-format-html"
title = "Replace django mark_safe string formatting with format_html"
cwe_ids = ["CWE-80", "CWE-79"]
rule_ids = ["B703", "B308"]
libraries = ["django"]
sources = ["https://docs.djangoproject.com/en/stable/ref/utils/#django.utils.html.format_html"]
version = "Django 3.2+"
+++
When: Code constructs an HTML snippet with f-strings, %, or .format() and wraps the result in django.utils.safestring.mark_safe().
Fix: Replace mark_safe() with django.utils.html.format_html(), passing a static HTML template string as the first argument and untrusted values as subsequent arguments. format_html() escapes every argument before substitution and returns a SafeString. Use format_html_join() when building repeated HTML elements from an iterable.
Avoid: Calling format_html(f"<span>{user_input}</span>") with an already-formatted string disables escaping of user_input and is equivalent to mark_safe().
```python
from django.utils.html import format_html

def render_badge(label: str, css_class: str) -> str:
    return format_html(
        '<span class="{}">{}</span>',
        css_class,
        label,
    )
```
