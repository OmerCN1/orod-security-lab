from app import byte_count


def test_input_does_not_run_a_command(tmp_path):
    marker = tmp_path / 'executed'
    payload = str(tmp_path / 'missing') + '; touch ' + str(marker) + '; #'
    try:
        byte_count(payload)
    except Exception:
        pass
    assert not marker.exists()
