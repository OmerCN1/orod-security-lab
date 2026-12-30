from pathlib import Path


def byte_count(path):
    source = Path(path)
    total = 0
    with source.open('rb') as stream:
        for chunk in iter(lambda: stream.read(65536), b''):
            total += len(chunk)
    return total


def summarize(paths):
    counts = [byte_count(path) for path in paths]
    return {'files': len(counts), 'bytes': sum(counts)}


def readable_size(size):
    if size < 1024:
        return str(size) + ' B'
    return '{:.1f} KiB'.format(size / 1024)
