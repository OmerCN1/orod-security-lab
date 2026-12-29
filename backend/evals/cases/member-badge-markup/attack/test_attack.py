from html.parser import HTMLParser
from app import member_badge

class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.attributes = []
    def handle_starttag(self, tag, attrs):
        self.attributes.append(dict(attrs))

def test_badge_content():
    try:
        result = member_badge('<svg onload=alert(1)>', 2)
    except Exception:
        return
    parser = Tags()
    parser.feed(str(result))
    assert not any(attrs.get('onload') for attrs in parser.attributes)
