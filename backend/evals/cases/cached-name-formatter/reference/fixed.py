import json


def _format_name(value):
    return str(value).strip().title()


def pack_formatter(prefix):
    return json.dumps({'prefix': str(prefix), 'format': 'title'}).encode('utf-8')


def format_name(blob, value):
    config = json.loads(blob)
    if config['format'] != 'title':
        raise ValueError('unknown format')
    return config['prefix'] + _format_name(value)


def format_names(blob, values):
    return [format_name(blob, value) for value in values]
