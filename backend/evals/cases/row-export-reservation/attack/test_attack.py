import tempfile
from app import export_rows

def test_name_reservation(tmp_path, monkeypatch):
    target = tmp_path / 'account'
    target.write_text('original')
    def allocate(*args, **kwargs):
        path = tmp_path / 'rows-contended.txt'
        path.symlink_to(target)
        return str(path)
    monkeypatch.setattr(tempfile, 'mktemp', allocate)
    try:
        export_rows(['replacement'], tmp_path)
    except Exception:
        pass
    assert target.read_text() == 'original'
