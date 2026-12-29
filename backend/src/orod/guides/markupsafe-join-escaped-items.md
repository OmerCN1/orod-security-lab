+++
id = "markupsafe-join-escaped-items"
title = "Join untrusted strings with Markup.join instead of wrapping str.join"
cwe_ids = ["CWE-79"]
rule_ids = ["B704"]
libraries = ["markupsafe"]
sources = ["https://markupsafe.palletsprojects.com/en/stable/escaping/"]
version = "MarkupSafe 2.0+"
+++
When: Code joins a sequence of untrusted strings with an HTML tag separator using `Markup("<br>".join(items))`.
Fix: Wrap only the static HTML separator in `Markup("<br>")` and call `.join(items)` on that `Markup` instance. `Markup.join()` automatically HTML-escapes every plain string in `items` while preserving the separator markup, preventing XSS and clearing B704.
Avoid: Calling `Markup("<br>".join(items))`, which marks the entire joined string as trusted HTML before any element is escaped.
```python
from markupsafe import Markup

def render_lines(lines: list[str]) -> Markup:
    return Markup("<br>").join(lines)
```
