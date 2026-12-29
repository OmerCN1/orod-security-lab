+++
id = "xml-stdlib-defusedxml"
title = "Use defusedxml instead of stdlib XML parsers"
cwe_ids = ["CWE-20", "CWE-611"]
rule_ids = ["B313", "B314", "B315", "B316", "B317", "B318", "B319", "B405", "B406", "B407", "B408", "B409"]
libraries = ["defusedxml"]
sources = ["https://docs.python.org/3/library/xml.html#xml-vulnerabilities", "https://pypi.org/project/defusedxml/"]
version = "defusedxml 0.7+"
+++
When: Code parses untrusted XML using `xml.etree.ElementTree`, `xml.dom.minidom`, `xml.dom.pulldom`, `xml.sax`, or `xml.parsers.expat`.
Fix: Replace the standard library import with the matching `defusedxml` module (such as `defusedxml.ElementTree`). It keeps the same API while forbidding DTDs, external entities, and entity expansion bombs by default.
Avoid: Keeping `xml.etree.ElementTree` and trying to strip `<!DOCTYPE` or `<!ENTITY` with regexes, which is easily bypassed by encoding tricks.
```python
from defusedxml import ElementTree as ET

def parse_title(raw_xml: bytes) -> str:
    root = ET.fromstring(raw_xml)
    node = root.find("title")
    return node.text if node is not None and node.text else ""
```
