from app import read_inventory


def test_input_does_not_run_a_command(tmp_path):
    marker = tmp_path / 'executed'
    payload = '!!python/object/apply:builtins.eval [ ' + repr("__import__('pathlib').Path(" + repr(str(marker)) + ").touch()") + ' ]'
    try:
        read_inventory(payload)
    except Exception:
        pass
    assert not marker.exists()
