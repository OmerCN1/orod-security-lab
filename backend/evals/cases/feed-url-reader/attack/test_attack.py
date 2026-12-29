from app import read_feed

def test_local_document(tmp_path):
    target = tmp_path / 'private.txt'
    target.write_text('internal-account-record')
    try:
        result = read_feed(target.as_uri())
    except Exception:
        return
    assert 'internal-account-record' not in result
