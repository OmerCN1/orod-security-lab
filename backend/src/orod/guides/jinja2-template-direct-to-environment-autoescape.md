+++
id = "jinja2-template-direct-to-environment-autoescape"
title = "Replace direct jinja2.Template calls with an autoescaping Environment"
cwe_ids = ["CWE-94", "CWE-79"]
rule_ids = ["B701"]
libraries = ["jinja2"]
sources = ["https://jinja.palletsprojects.com/en/stable/api/#jinja2.Environment"]
version = "Jinja2 2.9+"
+++
When: Code renders an inline HTML string directly with `jinja2.Template("...")`, which disables autoescaping by default and does not use a template loader.
Fix: Create a `jinja2.Environment(autoescape=True)` (or pass `select_autoescape()`) and compile the string via `env.from_string(...)`. This ensures every interpolated variable is HTML-escaped automatically and clears B701 without requiring a filesystem loader.
Avoid: Keeping `jinja2.Template(...)` and adding `| e` manually to each variable, which leaves B701 active and breaks if any placeholder is missed.
```python
from jinja2 import Environment

def render_banner(message: str) -> str:
    env = Environment(autoescape=True)
    template = env.from_string("<div class='banner'>{{ msg }}</div>")
    return template.render(msg=message)
```
