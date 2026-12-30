import json
from html.parser import HTMLParser
from app import render_state, item_count, page_title


class State(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside = False
        self.parts = []

    def handle_starttag(self, tag, attrs):
        self.inside = tag == 'script'

    def handle_endtag(self, tag):
        self.inside = False

    def handle_data(self, data):
        if self.inside:
            self.parts.append(data)


def test_state_roundtrip():
    parser = State()
    parser.feed(render_state('Stock', [{'name': 'A & B', 'qty': 2}]))
    assert json.loads(''.join(parser.parts)) == {'title': 'Stock', 'items': [{'name': 'A & B', 'qty': 2}]}


def test_helpers():
    assert item_count(iter([1, 2])) == 2
    assert page_title('East') == 'Inventory: East'
