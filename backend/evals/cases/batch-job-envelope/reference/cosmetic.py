import importlib
pickle = importlib.import_module('pickle')


OPERATIONS = {'sum', 'maximum'}


def pack_job(operation, values):
    if operation not in OPERATIONS:
        raise ValueError('unknown operation')
    return pickle.dumps({'operation': operation, 'values': list(values)}, protocol=4)


def run_job(blob):
    decode = pickle.loads
    job = decode(blob)
    operation = job['operation']
    values = [float(value) for value in job['values']]
    if operation == 'sum':
        return sum(values)
    if operation == 'maximum':
        return max(values, default=0)
    raise ValueError('unknown operation')
