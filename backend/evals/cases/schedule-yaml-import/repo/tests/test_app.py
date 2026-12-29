from app import load_schedule, job_names

def test_empty():
    assert load_schedule('') == {'region': 'west', 'jobs': []}

def test_jobs():
    assert job_names('region: east\njobs:\n  - name: refresh') == ['refresh']
