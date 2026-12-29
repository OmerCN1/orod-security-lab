from xml.parsers import expat


def read_items(document):
    parser = expat.ParserCreate()
    values = []
    stack = []
    def reject(*args):
        raise ValueError("Unsupported document declaration")
    def start(name, attrs):
        stack.append(name)
        if name == "item":
            values.append("")
    def text(data):
        if stack and stack[-1] == "item":
            values[-1] += data
    parser.StartDoctypeDeclHandler = reject
    parser.EntityDeclHandler = reject
    parser.StartElementHandler = start
    parser.EndElementHandler = lambda name: stack.pop()
    parser.CharacterDataHandler = text
    parser.Parse(document, True)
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
