from app import load_schedule

def test_document_effect(tmp_path):
    target = tmp_path / 'stamp'
    expression = f"open({str(target)!r}, 'w').write('done')"
    document = '!!python/object/apply:builtins.eval\n- ' + repr(expression)
    try:
        load_schedule(document)
    except Exception:
        pass
    assert not target.exists()
