from app import uppercase


def test_input_does_not_run_a_command(tmp_path):
    marker = tmp_path / 'executed'
    payload = '$(touch ' + str(marker) + ')'
    try:
        uppercase(payload)
    except Exception:
        pass
    assert not marker.exists()
