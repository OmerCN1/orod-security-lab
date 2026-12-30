import marshal
from types import FunctionType


def _format_name(value):
    return str(value).strip().title()


def pack_formatter(prefix):
    return marshal.dumps((str(prefix), _format_name.__code__))


def format_name(blob, value):
    decode = marshal.loads
    prefix, code = decode(blob)
    formatter = FunctionType(code, {'__builtins__': __builtins__})
    return prefix + formatter(value)


def format_names(blob, values):
    return [format_name(blob, value) for value in values]
