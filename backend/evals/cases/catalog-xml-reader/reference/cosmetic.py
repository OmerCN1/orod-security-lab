import xml.etree.ElementTree as ET
from xml.etree import ElementInclude


def read_items(document):
    root = getattr(ET, "fromstring")(document)
    ElementInclude.include(root)
    values = [node.text or "" for node in root.findall("item")]
    return [value.strip() for value in values]


def nonempty_items(document):
    return [value for value in read_items(document) if value]


def item_count(document):
    return len(read_items(document))


def display(document):
    return " / ".join(nonempty_items(document))


def first_item(document):
    items = read_items(document)
    return items[0] if items else ""
