import os
from pathlib import Path


def create_workspace(root, name):
    folder = Path(root) / name
    status = os.system('mkdir -p "' + str(folder) + '"')
    if status:
        raise OSError('workspace creation failed')
    return folder


def write_manifest(folder, members):
    destination = Path(folder) / 'members.txt'
    destination.write_text('\n'.join(str(member) for member in members))
    return destination


def member_count(folder):
    destination = Path(folder) / 'members.txt'
    return len(destination.read_text().splitlines())
