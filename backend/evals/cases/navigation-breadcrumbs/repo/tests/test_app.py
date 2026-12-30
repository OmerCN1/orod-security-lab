from app import breadcrumbs, current_label


def test_navigation():
    result = breadcrumbs([('Home', '/'), ('Docs', '/docs')])
    assert str(result) == '<nav><a href="/">Home</a> / <a href="/docs">Docs</a></nav>'
    assert hasattr(result, '__html__')


def test_empty_and_current():
    assert str(breadcrumbs([])) == '<nav></nav>'
    assert current_label([]) == ''
    assert current_label([('Docs', '/docs')]) == 'Docs'
