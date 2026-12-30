from app import parse_groups, effective_groups, group_label


def test_collections():
    assert parse_groups("{'editors', 'owners'}") == frozenset({'editors', 'owners'})
    assert parse_groups("('owners',)") == frozenset({'owners'})


def test_constructors():
    assert parse_groups('set()') == frozenset()
    assert parse_groups("frozenset(['owners'])") == frozenset({'owners'})
    assert effective_groups('set()') == frozenset({'readers'})


def test_label():
    assert group_label("['z', 'a', 'a']") == 'a, z'
