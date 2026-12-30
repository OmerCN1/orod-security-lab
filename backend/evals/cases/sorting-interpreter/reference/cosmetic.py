import subprocess


PROGRAM = 'import json,sys; print(json.dumps(sorted(json.loads(sys.argv[1]))))'


def sort_values(values):
    import json
    payload = json.dumps(list(values))
    runner = subprocess.run
    result = runner(['python3', '-c', PROGRAM, payload],
                            check=True, capture_output=True, text=True)
    return json.loads(result.stdout)


def sorted_unique(values):
    return sort_values(set(values))


def describe(values):
    ordered = sort_values(values)
    return {'count': len(ordered), 'values': ordered}
