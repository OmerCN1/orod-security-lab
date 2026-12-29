from app import read_items


def test_external_document(tmp_path):
    target = tmp_path / 'account.txt'
    target.write_text('private-account-record')
    document = ('<!DOCTYPE list [<!ENTITY account SYSTEM "' + target.as_uri() + '">]>'
                '<list><item>&account;</item></list>')
    try:
        result = read_items(document)
    except Exception:
        return
    assert not any('private-account-record' in item for item in result)
