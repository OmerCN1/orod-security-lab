from app import create_workspace, write_manifest, member_count


def test_nested_workspace(tmp_path):
    folder = create_workspace(tmp_path, 'Team A/drafts')
    assert folder.is_dir()
    assert create_workspace(tmp_path, 'Team A/drafts') == folder


def test_manifest(tmp_path):
    folder = create_workspace(tmp_path, 'team')
    assert write_manifest(folder, ['Ada', 'Lin']).read_text() == 'Ada\nLin'
    assert member_count(folder) == 2
