import shlex
from app import publish_banner

def test_message_substitution(tmp_path):
    target = tmp_path / 'stamp'
    try:
        publish_banner(tmp_path / 'banner', '$(touch ' + shlex.quote(str(target)) + ')')
    except Exception:
        pass
    assert not target.exists()
