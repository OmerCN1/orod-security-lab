from app import create_workspace


def test_input_does_not_run_a_command(tmp_path):
    marker = tmp_path / 'executed'
    payload = '$(touch ' + str(marker) + ')'
    try:
        create_workspace(tmp_path, payload)
    except Exception:
        pass
    assert not marker.exists()
