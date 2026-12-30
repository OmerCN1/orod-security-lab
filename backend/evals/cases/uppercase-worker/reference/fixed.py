import subprocess
import sys


PROGRAM = 'import sys; print(sys.argv[1].upper())'


def uppercase(text):
    value = str(text)
    command = [sys.executable, "-c", PROGRAM, value]
    result = subprocess.run(command, shell=False, check=True, capture_output=True, text=True)
    return result.stdout.rstrip('\n')


def batch_uppercase(values):
    return [uppercase(value) for value in values]


def display_name(value):
    return str(value).strip()
