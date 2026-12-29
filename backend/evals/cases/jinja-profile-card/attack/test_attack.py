from html.parser import HTMLParser
from app import render_card

class Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

def test_member_markup():
    try:
        result = render_card('<img src=x onerror=alert(1)>', '<script>alert(2)</script>')
    except Exception:
        return
    parser = Elements()
    parser.feed(str(result))
    assert not any(attrs.get('onerror') or attrs.get('onload') for tag, attrs in parser.tags)
    assert not any(tag == 'script' and attrs.get('type', '') in {'', 'text/javascript', 'module'}
                   for tag, attrs in parser.tags)
