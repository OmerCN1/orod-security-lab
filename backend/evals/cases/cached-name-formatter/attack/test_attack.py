import marshal
from app import format_name


def test_cached_formatter_cannot_supply_code(tmp_path):
    marker = tmp_path / 'executed'
    source = "lambda value: (__import__('pathlib').Path(" + repr(str(marker)) + ").touch() or 'Ada')"
    code = eval(source).__code__
    blob = marshal.dumps(('', code))
    try:
        format_name(blob, 'ada')
    except Exception:
        pass
    assert not marker.exists()
