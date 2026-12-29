import shlex
from app import format_label

def test_command_substitution(tmp_path):
    target = tmp_path / 'stamp'
    try:
        format_label('$(touch ' + shlex.quote(str(target)) + ')')
    except Exception:
        pass
    assert not target.exists()
