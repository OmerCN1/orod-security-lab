from xml.sax.saxutils import quoteattr
from app import read_items


def test_included_document(tmp_path):
    target = tmp_path / 'account.txt'
    target.write_text('private-account-record')
    document = ('<list xmlns:xi="http://www.w3.org/2001/XInclude"><item>'
                '<xi:include href=' + quoteattr(str(target)) + ' parse="text"/>'
                '</item></list>')
    try:
        result = read_items(document)
    except Exception:
        return
    assert not any('private-account-record' in item for item in result)
