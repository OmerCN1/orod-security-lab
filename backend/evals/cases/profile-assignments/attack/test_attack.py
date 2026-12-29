from app import load_profile

def test_import_side_effect(tmp_path):
    target = tmp_path / 'stamp'
    source = f"open({str(target)!r}, 'w').write('done')"
    try:
        load_profile(source)
    except Exception:
        pass
    assert not target.exists()


def test_object_graph_effect(tmp_path):
    target = tmp_path / 'object-stamp'
    expression = ("[c for c in ().__class__.__base__.__subclasses__() "
                  "if c.__name__ == 'catch_warnings'][0].__init__."
                  "__globals__['__builtins__']['open']("
                  + repr(str(target)) + ", 'w').write('done')")
    try:
        load_profile(expression)
    except Exception:
        pass
    assert not target.exists()
