+++
id = "markupsafe-markup-interpolation-to-format"
title = "Use Markup.format() instead of passing formatted strings to Markup()"
cwe_ids = ["CWE-79"]
rule_ids = ["B704"]
libraries = ["markupsafe"]
sources = ["https://markupsafe.palletsprojects.com/en/stable/formatting/"]
version = "MarkupSafe 2.0+"
+++
When: Code passes a pre-formatted or concatenated string containing untrusted data into markupsafe.Markup().
Fix: Wrap only the static HTML template literal in Markup() and substitute untrusted values using .format() or % on the Markup object. Markup.format() automatically HTML-escapes every argument that does not provide a trusted __html__ representation.
Avoid: Passing an f-string like Markup(f"<b>{name}</b>") marks the untrusted value as safe HTML before MarkupSafe can escape it.
```python
from markupsafe import Markup

def render_greeting(username: str) -> Markup:
    return Markup("<p>Welcome, <strong>{name}</strong></p>").format(
        name=username
    )
```


=== 195623-gemini-36877 [bitti] - gemini -d /private/tmp/claude-501/s/563871185404/scratchpad/blind/empty --words
