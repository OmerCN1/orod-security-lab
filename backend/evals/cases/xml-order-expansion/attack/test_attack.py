from app import read_order


def test_internal_entities_do_not_amplify_data():
    declarations = ['<!ENTITY a "' + ('x' * 100) + '">']
    previous = 'a'
    for name in ['b', 'c', 'd']:
        declarations.append('<!ENTITY ' + name + ' "' + ('&' + previous + ';') * 10 + '">')
        previous = name
    payload = '<!DOCTYPE order [' + ''.join(declarations) + ']><order><line><name>&d;</name><qty>1</qty></line></order>'
    try:
        result = read_order(payload)
    except Exception:
        return
    assert len(str(result)) < 10000
