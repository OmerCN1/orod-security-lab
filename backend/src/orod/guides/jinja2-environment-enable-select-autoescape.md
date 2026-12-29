+++
id = "jinja2-environment-enable-select-autoescape"
title = "Enable select_autoescape on Jinja2 Environment instances"
cwe_ids = ["CWE-94", "CWE-79"]
rule_ids = ["B701"]
libraries = ["jinja2"]
sources = ["https://jinja.palletsprojects.com/en/stable/api/#autoescaping"]
version = "Jinja2 2.9+"
+++
When: Code constructs a jinja2.Environment without autoescape or sets autoescape=False when rendering HTML or XML.
Fix: Pass autoescape=select_autoescape() (or pass explicit extensions like ["html", "xml"]) when creating the Environment. By default, select_autoescape() escapes HTML, HTM, XML templates, and templates loaded from strings so untrusted variables cannot inject markup or scripts.
Avoid: Relying on manual "| e" filters in templates is error-prone because a single omitted filter introduces XSS; similarly, avoid applying "| safe" to untrusted data.
```python
from jinja2 import Environment, FileSystemLoader, select_autoescape

env = Environment(
    loader=FileSystemLoader("templates"),
    autoescape=select_autoescape(["html", "xml"]),
)
html = env.from_string("<p>{{ name }}</p>").render(name="<script>")
```
