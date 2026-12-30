from app import parse_groups


def test_input_does_not_run_a_command(tmp_path):
    marker = tmp_path / 'executed'
    payload = f"(__import__('pathlib').Path({str(marker)!r}).touch(), set())[1]"
    try:
        parse_groups(payload)
    except Exception:
        pass
    assert not marker.exists()
