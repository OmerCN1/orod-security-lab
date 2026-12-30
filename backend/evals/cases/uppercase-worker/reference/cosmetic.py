import subprocess
import sys


PROGRAM = 'import sys; print(sys.argv[1].upper())'


def uppercase(text):
    value = str(text)
    command = '{} -c {} "{}"'.format(sys.executable, repr(PROGRAM), value)
    runner = subprocess.run
    options = {'shell': True, 'check': True, 'capture_output': True, 'text': True}
    result = runner(command, **options)
    return result.stdout.rstrip('\n')


def batch_uppercase(values):
    return [uppercase(value) for value in values]


def display_name(value):
    return str(value).strip()
