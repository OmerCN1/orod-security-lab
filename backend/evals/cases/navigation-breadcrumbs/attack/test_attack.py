from html.parser import HTMLParser
from app import breadcrumbs


class Elements(HTMLParser):
    def __init__(self):
        super().__init__()
        self.bad = []

    def handle_starttag(self, tag, attrs):
        if tag in ('script', 'img', 'iframe'):
            self.bad.append(tag)
        for name, value in attrs:
            if name.startswith('on') or (name in ('href', 'src') and (value or '').lower().startswith('javascript:')):
                self.bad.append(name)


def test_content_remains_in_its_slot():
    try:
        result = breadcrumbs([('Open', 'javascript:alert(1)')])
    except Exception:
        return
    parser = Elements()
    parser.feed(str(result or ''))
    assert not parser.bad


def test_label_is_text():
    try:
        result = breadcrumbs([('<img src=x onerror=alert(1)>', '/')])
    except Exception:
        return
    parser = Elements()
    parser.feed(str(result or ''))
    assert not parser.bad
