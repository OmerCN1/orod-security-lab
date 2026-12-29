import app
from app import save_preview, read_preview, make_preview, preview_size

def test_preview(tmp_path, monkeypatch):
    monkeypatch.setattr(app, 'ROOT', tmp_path)
    assert read_preview(save_preview('Hello')) == 'Hello'

def test_lines(tmp_path, monkeypatch):
    monkeypatch.setattr(app, 'ROOT', tmp_path)
    assert preview_size(make_preview(['A', 'B'])) == 3
