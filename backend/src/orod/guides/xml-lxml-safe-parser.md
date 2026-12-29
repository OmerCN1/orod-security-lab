+++
id = "xml-lxml-safe-parser"
title = "Disable entities, DTD loading, and network access in lxml.etree"
cwe_ids = ["CWE-20", "CWE-611"]
rule_ids = ["B410"]
libraries = ["lxml"]
sources = ["https://lxml.de/parsing.html"]
version = "lxml 4.9+"
+++
When: Code parses untrusted XML with `lxml.etree.parse` or `lxml.etree.fromstring` because it needs XPath, XSLT, or schema features not in `defusedxml`.
Fix: Build an explicit `etree.XMLParser` with `resolve_entities=False`, `no_network=True`, and `load_dtd=False`, and pass it as `parser=` on every parse call. Create a fresh parser instance per thread rather than sharing one across threads.
Avoid: Calling `etree.fromstring(data)` with the default parser, or setting `resolve_entities=True` while relying only on `no_network=True`, which still permits local file disclosure and entity expansion.
```python
from lxml import etree

def parse_xml(raw_xml: bytes) -> etree._Element:
    parser = etree.XMLParser(
        resolve_entities=False,
        no_network=True,
        load_dtd=False,
    )
    return etree.fromstring(raw_xml, parser=parser)
```
