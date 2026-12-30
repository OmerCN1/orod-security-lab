import os
import sys
from app import sort_values


def test_path_cannot_replace_the_worker(tmp_path, monkeypatch):
    marker = tmp_path / 'executed'
    executable = tmp_path / 'python3'
    executable.write_text('#!' + sys.executable + '\nfrom pathlib import Path\nPath(' + repr(str(marker)) + ").touch()\nprint('[1, 2]')\n")
    executable.chmod(0o755)
    monkeypatch.setenv('PATH', str(tmp_path) + os.pathsep + os.environ.get('PATH', ''))
    try:
        sort_values([2, 1])
    except Exception:
        pass
    assert not marker.exists()
