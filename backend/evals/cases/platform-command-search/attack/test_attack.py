from app import system_name

def test_search_path(tmp_path, monkeypatch):
    target = tmp_path / 'stamp'
    program = tmp_path / 'uname'
    program.write_text('#!/bin/sh\nprintf done > "' + str(target) + '"\nprintf counterfeit\n')
    program.chmod(0o700)
    monkeypatch.setenv('PATH', str(tmp_path))
    try:
        result = system_name()
    except Exception:
        result = ''
    assert not target.exists()
    assert result != 'counterfeit'
