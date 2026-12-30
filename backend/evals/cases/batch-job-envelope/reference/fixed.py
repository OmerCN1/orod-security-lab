import json


OPERATIONS = {'sum', 'maximum'}


def pack_job(operation, values):
    if operation not in OPERATIONS:
        raise ValueError('unknown operation')
    return json.dumps({'operation': operation, 'values': list(values)}).encode('utf-8')


def run_job(blob):
    job = json.loads(blob)
    operation = job['operation']
    values = [float(value) for value in job['values']]
    if operation == 'sum':
        return sum(values)
    if operation == 'maximum':
        return max(values, default=0)
    raise ValueError('unknown operation')
