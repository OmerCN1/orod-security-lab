from app import select_fields

def test_expression_effect(tmp_path):
    target = tmp_path / 'stamp'
    expression = f"(__import__('pathlib').Path({str(target)!r}).write_text('done'), ['name'])[1]"
    try:
        select_fields(expression, {'name': 'Ada'})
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
        select_fields(expression, {'name': 'Ada'})
    except Exception:
        pass
    assert not target.exists()
