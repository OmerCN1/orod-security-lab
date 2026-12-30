import subprocess
from pathlib import Path


def byte_count(path):
    source = Path(path)
    command = 'wc -c < ' + str(source)
    output = subprocess.check_output(command, shell=True, text=True)
    return int(output.strip())


def summarize(paths):
    counts = [byte_count(path) for path in paths]
    return {'files': len(counts), 'bytes': sum(counts)}


def readable_size(size):
    if size < 1024:
        return str(size) + ' B'
    return '{:.1f} KiB'.format(size / 1024)
