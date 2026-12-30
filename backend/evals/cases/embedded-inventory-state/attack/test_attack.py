from html.parser import HTMLParser
from app import render_state


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


def test_json_cannot_end_its_container():
    try:
        result = render_state('Stock', ['</script><img src=x onerror=alert(1)>'])
    except Exception:
        return
    parser = Tags()
    parser.feed(result or '')
    assert not any(tag == 'img' or any(k.startswith('on') for k in attrs) for tag, attrs in parser.tags)
    assert sum(tag == 'script' for tag, _ in parser.tags) <= 1
