import io
import xml.sax
from xml.dom import minidom


def read_items(document):
    parser = xml.sax.make_parser()
    parser.setFeature(xml.sax.handler.feature_external_ges, True)
    reader = minidom.parse
    root = reader(io.StringIO(document), parser=parser)
    values = ["".join(n.data for n in node.childNodes if n.nodeType == n.TEXT_NODE)
              for node in root.getElementsByTagName("item")]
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
