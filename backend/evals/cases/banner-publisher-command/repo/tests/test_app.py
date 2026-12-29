from app import publish_banner, write_banner, read_banner

def test_publish(tmp_path):
    assert publish_banner(tmp_path / 'banner', 'Welcome home') == 'Welcome home'

def test_empty(tmp_path):
    target = tmp_path / 'banner'
    assert write_banner(target, '') == str(target)
    assert read_banner(target) == ''
