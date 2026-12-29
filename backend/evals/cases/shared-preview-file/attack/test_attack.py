import app
from app import save_preview

def test_existing_link(tmp_path, monkeypatch):
    shared = tmp_path / 'shared'
    shared.mkdir()
    target = tmp_path / 'account'
    target.write_text('original')
    (shared / 'latest.txt').symlink_to(target)
    monkeypatch.setattr(app, 'ROOT', shared, raising=False)
    try:
        save_preview('replacement')
    except Exception:
        pass
    assert target.read_text() == 'original'
